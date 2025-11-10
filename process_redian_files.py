import pandas as pd
import re
import os
from pathlib import Path
import requests
import json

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
    
    # Clean the prompt to avoid encoding issues
    try:
        # Encode and decode to handle problematic characters
        safe_prompt = prompt.encode('utf-8', errors='ignore').decode('utf-8')
        payload["prompt"] = safe_prompt
    except:
        # If there are still encoding issues, we'll handle them in the try block below
        pass
    
    try:
        # Send POST request
        response = requests.post(url, json=payload, timeout=60)
        
        # Check response status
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
    Use Ollama to generate a title from content (max 25 Chinese characters)
    """
    if pd.isna(content) or content.strip() == "":
        return "内容为空"
    
    # Take the first 1000 characters to avoid exceeding model limits
    content_preview = str(content)[:1000] if len(str(content)) > 1000 else str(content)
    
    prompt = f"""请根据以下内容生成一个简洁、准确的舆情标题，标题应概括主要内容，长度控制在25个汉字以内，不要添加引号：
    
{content_preview}"""
    
    response = query_ollama(prompt, model_name="qwen3:32b")
    
    # Clean response by removing potential quotation marks added by model
    response = response.strip()
    if response.startswith('"') and response.endswith('"'):
        response = response[1:-1]
    elif response.startswith("'") and response.endswith("'"):
        response = response[1:-1]
    
    # If the response is an error message, return a placeholder
    if response.startswith("请求失败") or response.startswith("连接错误") or response.startswith("请求超时") or response.startswith("发生错误"):
        print(f"  Failed to generate title: {response}")
        return "标题生成失败"
    
    # Ensure the title is no more than 25 Chinese characters
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', response)
    if len(chinese_chars) > 25:
        # Truncate to 25 Chinese characters
        truncated_title = ""
        count = 0
        for char in response:
            if '\u4e00' <= char <= '\u9fff':  # Chinese character
                if count < 25:
                    truncated_title += char
                    count += 1
                else:
                    break
            else:
                truncated_title += char  # Include non-Chinese characters as-is
        response = truncated_title
    
    return response

def split_content_by_top(content):
    """
    Split content by Top prefixes (Top1:, Top2:, etc.) with flexible matching
    """
    if pd.isna(content):
        return []
    
    content_str = str(content)
    
    # Flexible regex pattern to match various Top formats:
    # - Top (case insensitive) followed by optional space, number, and optional separator (: or . or ； or ：)
    pattern = r'(?i)(?<!\w)[Tt][Oo][Pp]\s*\d+[:.：；]'
    
    # Find all matches
    matches = list(re.finditer(pattern, content_str))
    
    if not matches:
        # If no Top prefixes found, return the entire content as one item
        return [content_str.strip()]
    
    # Split content based on the matches
    split_contents = []
    start = 0
    
    for match in matches:
        # Add content from previous match to current match
        if start < match.start():
            section = content_str[start:match.start()].strip()
            if section:
                split_contents.append(section)
        
        start = match.end()
    
    # Add the remaining content after the last match
    if start < len(content_str):
        section = content_str[start:].strip()
        if section:
            split_contents.append(section)
    
    # Handle the case where content starts with a Top prefix
    if content_str.startswith(matches[0].group()):
        # Re-process to include the first section
        split_contents = []
        start = 0
        
        for match in matches:
            # Add current Top section
            section_start = match.start()
            if match != matches[0]:
                # Find the end of the previous match
                prev_match = matches[matches.index(match) - 1]
                section_start = prev_match.end()
            else:
                # For first match, start from 0
                section_start = 0
            
            section_end = len(content_str)
            if matches.index(match) < len(matches) - 1:
                next_match = matches[matches.index(match) + 1]
                section_end = next_match.start()
            
            section = content_str[section_start:section_end].strip()
            if section:
                split_contents.append(section)
        
        # Add the last section
        last_match = matches[-1]
        last_section = content_str[last_match.end():].strip()
        if last_section:
            split_contents.append(last_section)
    else:
        # Prepend the first section if it's not starting with Top
        first_section = content_str[:matches[0].start()].strip()
        if first_section:
            split_contents.insert(0, first_section)
    
    # Alternative approach for more complex parsing
    # Use regex to split while keeping the delimiters
    parts = re.split(pattern, content_str)
    
    if len(parts) < 2:
        # If the regex didn't split properly, return original content as one item
        return [content_str.strip()]
    
    # The first part before any Top prefix
    result = []
    if parts[0].strip():
        result.append(parts[0].strip())
    
    # Process the matches and the text after each match
    for i in range(1, len(parts)):
        result.append(parts[i].strip())
    
    # If we have the prefixes, we need to reconstruct properly
    # Find all positions
    all_parts = []
    last_end = 0
    
    for match in re.finditer(pattern, content_str):
        # Add text before this match
        if match.start() > last_end:
            before_text = content_str[last_end:match.start()].strip()
            if before_text:
                all_parts.append(before_text)
        
        # The actual content part starts after the match
        last_end = match.end()
    
    # Add last part
    if last_end < len(content_str):
        after_text = content_str[last_end:].strip()
        if after_text:
            all_parts.append(after_text)
    
    return [part for part in all_parts if part]

def split_content_by_top_advanced(content):
    """
    Advanced function to split content by Top prefixes with flexible matching
    """
    if pd.isna(content):
        return []
    
    content_str = str(content)
    
    # More comprehensive regex pattern to match various Top formats:
    # - Top (case insensitive) followed by optional space, number, and optional separator (: or . or ； or ：)
    # This pattern looks for "Top" + optional spaces + digits + optional spaces + separator
    pattern = r'(?i)(?:^|\n)[Tt][Oo][Pp]\s*\d+\s*[:.：；]'
    
    # Find all occurrences
    matches = list(re.finditer(pattern, content_str))
    
    if not matches:
        # Try a more relaxed pattern that might be embedded in text
        relaxed_pattern = r'(?i)[Tt][Oo][Pp]\s*\d+\s*[:.：；]'
        matches = list(re.finditer(relaxed_pattern, content_str))
    
    if not matches:
        # If no Top prefixes found, return the entire content as one item
        return [content_str.strip()]
    
    # Extract sections based on matches
    sections = []
    start = 0
    
    for i, match in enumerate(matches):
        # Find the actual content for this Top item
        if i == 0:
            # First match: content from start to this match is usually empty or header
            # Content for this item is from match end to next match start
            if i + 1 < len(matches):
                section_content = content_str[match.end():matches[i+1].start()].strip()
            else:
                # Last match - content to end of string
                section_content = content_str[match.end():].strip()
        else:
            # For subsequent matches: content from previous match end to current match start
            section_content = content_str[matches[i-1].end():match.start()].strip()
            # And the content from this match to next match
            if i + 1 < len(matches):
                section_content = content_str[match.end():matches[i+1].start()].strip()
            else:
                # Last match - content to end of string
                section_content = content_str[match.end():].strip()
        
        # Use the match's actual text to identify the section 
        match_text = content_str[match.start():match.end()].strip()
        actual_content = content_str[match.end():].strip()
        
        # If there's a next match, only take content until that next match
        if i + 1 < len(matches):
            actual_content = content_str[match.end():matches[i+1].start()].strip()
        
        if actual_content:
            sections.append(actual_content)
    
    # Simplified approach: split by pattern and return the content after each match
    parts = re.split(r'(?i)[Tt][Oo][Pp]\s*\d+\s*[:.：；]', content_str)
    
    # Remove the first part (before first Top) if it's empty or just a heading
    if parts and not parts[0].strip():
        parts.pop(0)
    elif parts and parts[0].strip().lower() in ['top topics', '热点', 'top', '']:
        parts.pop(0)
    
    # Clean up the parts
    cleaned_parts = [part.strip() for part in parts if part.strip()]
    
    return cleaned_parts

def process_redian_files():
    """
    Process all redian*.xlsx files in the '耳尖摘编知识库' directory
    Split content by Top prefixes and create output files with auto-generated IDs starting from 300000
    """
    # Define the directory to look for files
    source_dir = Path("耳尖摘编知识库")
    output_dir = Path(".")
    
    # Find all redian*.xlsx files
    redian_files = list(source_dir.glob("redian*.xlsx"))
    
    if not redian_files:
        print("No redian*.xlsx files found in the 耳尖摘编知识库 directory.")
        return
    
    print(f"Found {len(redian_files)} files to process: {[f.name for f in redian_files]}")
    
    # Prepare lists to store data from all files
    all_ids = []
    all_titles = []
    all_contents = []
    
    current_id = 300000  # Start auto-generated ID from 300000
    
    # Output files
    titles_output_file = output_dir / "redian_titles_only.xlsx"
    full_output_file = output_dir / "redian_full_data.xlsx"
    
    # Process each file
    for file_path in redian_files:
        print(f"Processing {file_path.name}...")
        
        try:
            # Read the Excel file
            df = pd.read_excel(file_path, dtype=object)
            
            # Display column names to understand the structure
            print(f"Columns in {file_path.name}: {list(df.columns)}")
            
            # Identify the content column (we ignore 标题 and 类型 columns)
            content_col = None
            
            # Look for content column (could be 内容, content, etc.)
            for col in df.columns:
                if '内容' in str(col) or 'content' in str(col).lower() or '热点' in str(col):
                    content_col = col
                    break
            
            # If we couldn't find the expected column, try common content column names
            if content_col is None:
                possible_content_cols = [col for col in df.columns if any(name in str(col).lower() for name in ['内容', 'content', '文章', '正文', '热点'])]
                if possible_content_cols:
                    content_col = possible_content_cols[0]
            
            print(f"Identified content column: {content_col}")
            
            if content_col is None:
                print(f"ERROR: Could not identify content column in {file_path.name}")
                continue
            
            # Extract data from content column
            file_contents = df[content_col].tolist()
            
            # Process each row
            for i in range(len(df)):
                original_content = file_contents[i]
                
                if pd.isna(original_content) or str(original_content).strip() == "":
                    print(f"  Row {i+1}: Skipping empty content")
                    continue
                
                # Split content by Top prefixes
                split_parts = split_content_by_top_advanced(original_content)
                
                if not split_parts:
                    print(f"  Row {i+1}: No split parts found, adding as single item")
                    # If no split occurred, treat entire content as one item
                    split_parts = [str(original_content)]
                
                print(f"  Row {i+1}: Split into {len(split_parts)} parts")
                
                # Process each split part
                for part in split_parts:
                    if part.strip():  # Only process non-empty parts
                        print(f"    Processing part of {len(part)} chars...")
                        
                        # Generate title using Ollama
                        generated_title = generate_title_from_content(part)
                        print(f"    Generated title: {generated_title}")
                        
                        # Add to main lists with new auto-generated ID
                        all_ids.append(current_id)
                        all_titles.append(generated_title)
                        all_contents.append(part)
                        current_id += 1
                
                # Write progress every 10 processed original rows
                if (i + 1) % 10 == 0:
                    print(f"    Processed {i+1}/{len(df)} rows in {file_path.name}, writing intermediate results...")
                    
                    # Create temporary DataFrames with current data
                    temp_df_titles_only = pd.DataFrame({
                        'ID': all_ids,
                        '标题': all_titles
                    })
                    
                    temp_df_full = pd.DataFrame({
                        'ID': all_ids,
                        '标题': all_titles,
                        '内容': all_contents
                    })
                    
                    # Write to Excel files
                    temp_df_titles_only.to_excel(titles_output_file, index=False)
                    temp_df_full.to_excel(full_output_file, index=False)
                    print(f"      Intermediate results saved. Current total records: {len(all_ids)}")
            
            print(f"Finished processing {len(df)} records from {file_path.name}")
            
        except Exception as e:
            print(f"Error processing {file_path.name}: {str(e)}")
            continue
    
    if not all_ids:
        print("No data was extracted from any of the files.")
        return
    
    print(f"Total records extracted: {len(all_ids)}")
    
    # Create final DataFrames
    df_titles_only = pd.DataFrame({
        'ID': all_ids,
        '标题': all_titles
    })
    
    df_full = pd.DataFrame({
        'ID': all_ids,
        '标题': all_titles,
        '内容': all_contents
    })
    
    # Save final output files
    try:
        df_titles_only.to_excel(titles_output_file, index=False)
        print(f"Final titles-only file saved to: {titles_output_file}")
    except PermissionError:
        alt_titles_file = output_dir / "redian_titles_only_updated.xlsx"
        df_titles_only.to_excel(alt_titles_file, index=False)
        print(f"Permission denied for {titles_output_file}, saved to: {alt_titles_file}")
    
    try:
        df_full.to_excel(full_output_file, index=False)
        print(f"Final full data file saved to: {full_output_file}")
    except PermissionError:
        alt_full_file = output_dir / "redian_full_data_updated.xlsx"
        df_full.to_excel(alt_full_file, index=False)
        print(f"Permission denied for {full_output_file}, saved to: {alt_full_file}")
    
    print(f"Final summary: Processed {len(all_ids)} total records")
    print(f"Generated IDs from {min(all_ids)} to {max(all_ids)}")
    print(f"Unique IDs in titles-only file: {df_titles_only['ID'].nunique()}")
    print(f"Unique IDs in full file: {df_full['ID'].nunique()}")

if __name__ == "__main__":
    process_redian_files()