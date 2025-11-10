import pandas as pd
import re
import os
from pathlib import Path
from bs4 import BeautifulSoup
import requests
import json
import time

def clean_html(content):
    """
    Clean HTML content by removing non-content tags and preserving text
    """
    if pd.isna(content):
        return content
    
    # Convert to string in case it's not already
    content = str(content)
    
    # Use BeautifulSoup to parse HTML and extract text
    soup = BeautifulSoup(content, 'html.parser')
    
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    
    # Get text and clean it up
    text = soup.get_text()
    
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    return text

def query_ollama(prompt, model_name="llama3", base_url="https://1112zsym17268.vicp.fun", stream=False):
    """
    向Ollama模型发送提问并获取回复
    """
    # 构造API地址
    url = f"{base_url}/api/generate"
    
    # 构造请求数据
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": stream
    }
    
    try:
        # 发送POST请求
        response = requests.post(url, json=payload, timeout=60)
        
        # 检查响应状态
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "未收到有效回复")
        else:
            return f"请求失败，状态码：{response.status_code}，错误信息：{response.text}"
            
    except requests.exceptions.ConnectionError:
        return "连接错误：无法访问Ollama服务，请检查地址是否正确或服务是否正常运行"
    except requests.exceptions.Timeout:
        return "请求超时：模型响应时间过长，请稍后重试"
    except Exception as e:
        return f"发生未知错误：{str(e)}"

def generate_title_from_content(content):
    """
    Use Ollama to generate a news-like title from content
    """
    if pd.isna(content) or content.strip() == "":
        return "内容为空，无法生成标题"
    
    prompt = f"""根据以下内容生成一个简洁、准确的新闻标题，标题应具有新闻性，概括主要内容，长度控制在20字以内，不要添加引号：
    
{content[:1000]}"""  # Limit content to first 1000 chars to avoid exceeding model limits
    
    response = query_ollama(prompt, model_name="qwen3:32b")
    
    # Clean response by removing potential quotation marks added by model
    response = response.strip()
    if response.startswith('"') and response.endswith('"'):
        response = response[1:-1]
    elif response.startswith("'") and response.endswith("'"):
        response = response[1:-1]
    
    return response

def split_content_by_events(content):
    """
    Use Ollama to split content into separate events
    """
    if pd.isna(content) or content.strip() == "":
        return [{"content": content, "title": "内容为空"}]
    
    prompt = f"""请将以下文本按不同事件或主题拆分成独立的段落，每段包含一个完整的事件或主题。请严格按照以下JSON格式返回：
    
[
  {{"title": "事件标题1", "content": "事件内容1"}},
  {{"title": "事件标题2", "content": "事件内容2"}}
]

内容如下：
{content[:3000]}"""  # Limit content to avoid exceeding model limits
    
    response = query_ollama(prompt, model_name="qwen3:32b")
    
    try:
        # Try to parse the response as JSON
        import json
        result = json.loads(response)
        return result
    except json.JSONDecodeError:
        # If JSON parsing fails, return a single entry with original content
        return [{"content": content, "title": generate_title_from_content(content)}]

def clean_title(title):
    """
    Remove content within 【】 brackets and trim whitespace
    """
    if pd.isna(title):
        return title
    
    # Convert to string in case it's not already
    title = str(title)
    
    # Remove content within 【】 brackets using regex
    cleaned_title = re.sub(r'【[^】]*】', '', title)
    
    # Also remove content within [] brackets if present
    cleaned_title = re.sub(r'\[[^\]]*\]', '', cleaned_title)
    
    # Trim leading/trailing whitespace
    cleaned_title = cleaned_title.strip()
    
    return cleaned_title

def is_summary_title(title):
    """
    Check if a title is a summary or general type that doesn't reflect specific content
    """
    if pd.isna(title):
        return False
    
    title = str(title)
    
    # Check for pattern-based titles that summarize content generally
    summary_patterns = [
        '本时段热点舆情总结',
        '本时间段舆情总体态势', 
        '一周来热点舆情概括总结',
        '本时段热点舆情概括总结',
        '本时段舆情概括总结',
        '一周来热点舆情概括总结',
        '时政、经济民生、社会热点'
    ]
    
    for pattern in summary_patterns:
        if pattern in title:
            return True
    
    # Check for "研判" titles that contain general summaries
    if '研判' in title and any(keyword in title for keyword in ['总结', '概括', '整体', '态势']):
        return True
    
    return False

def process_yanpan_files():
    """
    Process all yanpan*.xlsx files in the '耳尖摘编知识库' directory
    Extract content, clean it, split summary content into separate events, and create output files with auto-generated IDs
    """
    # Define the directory to look for files
    source_dir = Path("耳尖摘编知识库")
    output_dir = Path(".")
    
    # Find all yanpan*.xlsx files
    yanpan_files = list(source_dir.glob("yanpan*.xlsx"))
    
    if not yanpan_files:
        print("No yanpan*.xlsx files found in the 耳尖摘编知识库 directory.")
        return
    
    print(f"Found {len(yanpan_files)} files to process: {[f.name for f in yanpan_files]}")
    
    # Prepare lists to store data from all files
    all_ids = []
    all_titles = []
    all_contents = []
    
    current_id = 100000  # Start auto-generated ID from 100000
    
    # Process each file
    for file_path in yanpan_files:
        print(f"Processing {file_path.name}...")
        
        try:
            # Read the Excel file
            df = pd.read_excel(file_path)
            
            # Display column names to understand the structure
            print(f"Columns in {file_path.name}: {list(df.columns)}")
            
            # Identify the required columns
            # We'll try to find title and content columns
            title_col = None
            content_col = None
            
            # Look for title column (could be 标题, title, etc.)
            for col in df.columns:
                if '标题' in str(col) or 'title' in str(col).lower():
                    title_col = col
                    break
            
            # Look for content column (could be 内容, content, etc.)
            for col in df.columns:
                if '内容' in str(col) or 'content' in str(col).lower():
                    content_col = col
                    break
            
            # If we couldn't find the expected columns, try to guess based on available columns
            if title_col is None:
                # Try common title column names
                possible_title_cols = [col for col in df.columns if any(name in str(col).lower() for name in ['标题', 'title', '标题内容', '标题信息'])]
                if possible_title_cols:
                    title_col = possible_title_cols[0]
            
            if content_col is None:
                # Try common content column names
                possible_content_cols = [col for col in df.columns if any(name in str(col).lower() for name in ['内容', 'content', '文章', '正文'])]
                if possible_content_cols:
                    content_col = possible_content_cols[0]
            
            print(f"Identified columns - Title: {title_col}, Content: {content_col}")
            
            # Extract data, handling missing columns gracefully
            file_titles = df[title_col].tolist() if title_col else [None] * len(df)
            file_contents = df[content_col].tolist() if content_col else [None] * len(df)
            
            # Process each row
            for i in range(len(df)):
                original_title = file_titles[i]
                original_content = file_contents[i]
                
                # Clean content (remove HTML tags and get text)
                cleaned_content = clean_html(original_content)
                
                # Clean title
                cleaned_title = clean_title(original_title)
                
                # Check if title is a summary type that needs to be split
                if is_summary_title(cleaned_title):
                    print(f"  Processing summary title: {cleaned_title[:50]}...")
                    
                    # Use Ollama to split content into separate events
                    split_events = split_content_by_events(cleaned_content)
                    
                    print(f"  Split into {len(split_events)} events")
                    
                    for event in split_events:
                        event_title = event.get("title", generate_title_from_content(event.get("content", "")))
                        event_content = event.get("content", "")
                        
                        # Add to main lists with new auto-generated ID
                        all_ids.append(current_id)
                        all_titles.append(event_title)
                        all_contents.append(event_content)
                        current_id += 1
                        
                        print(f"    New entry: ID {current_id-1}, Title: {event_title[:50]}...")
                else:
                    # Check if title contains "研判" and generate new title if so
                    if pd.notna(cleaned_title) and "研判" in cleaned_title:
                        print(f"  Processing title with '研判': {cleaned_title[:50]}...")
                        generated_title = generate_title_from_content(cleaned_content)
                        print(f"  Generated title: {generated_title}")
                        
                        # Use the generated title if it's not an error message
                        if not generated_title.startswith("请求失败") and not generated_title.startswith("连接错误") and not generated_title.startswith("请求超时") and not generated_title.startswith("发生错误"):
                            cleaned_title = generated_title
                        else:
                            print(f"    Failed to generate title, keeping original cleaned title: {cleaned_title}")
                    
                    # Add to main lists with new auto-generated ID
                    all_ids.append(current_id)
                    all_titles.append(cleaned_title)
                    all_contents.append(cleaned_content)
                    current_id += 1
            
            print(f"Processed {len(df)} records from {file_path.name}")
            
        except Exception as e:
            print(f"Error processing {file_path.name}: {str(e)}")
            continue
    
    if not all_ids:
        print("No data was extracted from any of the files.")
        return
    
    print(f"Total records extracted: {len(all_ids)}")
    
    # Create DataFrame with auto-generated ID and cleaned titles only
    df_titles_only = pd.DataFrame({
        'ID': all_ids,
        '标题': all_titles
    })
    
    # Remove any rows where both ID and 标题 are null
    df_titles_only = df_titles_only.dropna(subset=['ID', '标题'], how='all')
    
    # Create DataFrame with auto-generated ID, cleaned titles, and content
    df_full = pd.DataFrame({
        'ID': all_ids,
        '标题': all_titles,
        '内容': all_contents
    })
    
    # Remove any rows where all three columns are null
    df_full = df_full.dropna(subset=['ID', '标题', '内容'], how='all')
    
    # Save to output files
    titles_output_file = output_dir / "yanpan_titles_only.xlsx"
    full_output_file = output_dir / "yanpan_full_data.xlsx"
    
    try:
        df_titles_only.to_excel(titles_output_file, index=False)
        print(f"Saved titles-only file to: {titles_output_file}")
    except PermissionError:
        alt_titles_file = output_dir / "yanpan_titles_only_updated.xlsx"
        df_titles_only.to_excel(alt_titles_file, index=False)
        print(f"Permission denied for {titles_output_file}, saved to: {alt_titles_file}")
    
    try:
        df_full.to_excel(full_output_file, index=False)
        print(f"Saved full data file to: {full_output_file}")
    except PermissionError:
        alt_full_file = output_dir / "yanpan_full_data_updated.xlsx"
        df_full.to_excel(alt_full_file, index=False)
        print(f"Permission denied for {full_output_file}, saved to: {alt_full_file}")
    
    print(f"Processed {len(all_ids)} total records")
    print(f"Generated IDs from {min(all_ids)} to {max(all_ids)}")
    print(f"Unique IDs in titles-only file: {df_titles_only['ID'].nunique()}")
    print(f"Unique IDs in full file: {df_full['ID'].nunique()}")

if __name__ == "__main__":
    process_yanpan_files()