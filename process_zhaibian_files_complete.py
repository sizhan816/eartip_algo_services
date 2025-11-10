import pandas as pd
import re
import os
from pathlib import Path
import requests
import json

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

def count_chinese_chars(text):
    """
    Count the number of Chinese characters in a text
    """
    if pd.isna(text):
        return 0
    
    # Find all Chinese characters (Unicode range: \u4e00-\u9fff)
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', str(text))
    return len(chinese_chars)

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

def shorten_title_with_ollama(title):
    """
    Use Ollama to shorten titles that are too long
    """
    if pd.isna(title):
        return title
    
    title = str(title)
    
    # If the title is already short enough, return it as is
    if count_chinese_chars(title) <= 30:
        return title
    
    # Create prompt to shorten the title
    prompt = f"""请将以下标题精简为30个汉字以内的简洁版本，保留核心信息和关键词，不要添加引号：
    
{title}"""
    
    response = query_ollama(prompt, model_name="qwen3:32b")
    
    # Clean response by removing potential quotation marks added by model
    response = response.strip()
    if response.startswith('"') and response.endswith('"'):
        response = response[1:-1]
    elif response.startswith("'") and response.endswith("'"):
        response = response[1:-1]
    
    # If the response is an error message, return the original title
    if response.startswith("请求失败") or response.startswith("连接错误") or response.startswith("请求超时") or response.startswith("发生错误"):
        print(f"  Failed to shorten title: {response}")
        return title
    
    return response

def process_zhaibian_files():
    """
    Process all zhaibian*.xlsx files in the '耳尖摘编知识库' directory
    Extract content, clean titles, and create output files with auto-generated IDs starting from 200000
    For titles with more than 30 Chinese characters, use Ollama to shorten them
    """
    # Define the directory to look for files
    source_dir = Path("耳尖摘编知识库")
    output_dir = Path(".")
    
    # Find all zhaibian*.xlsx files
    zhaibian_files = list(source_dir.glob("zhaibian*.xlsx"))
    
    if not zhaibian_files:
        print("No zhaibian*.xlsx files found in the 耳尖摘编知识库 directory.")
        return
    
    print(f"Found {len(zhaibian_files)} files to process: {[f.name for f in zhaibian_files]}")
    
    # Prepare lists to store data from all files
    all_ids = []
    all_titles = []
    all_contents = []
    
    current_id = 200000  # Start auto-generated ID from 200000
    
    # Process each file
    for file_path in zhaibian_files:
        print(f"Processing {file_path.name}...")
        
        try:
            # Read the Excel file
            df = pd.read_excel(file_path, dtype=object)  # Use object type to preserve original content
            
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
            
            print(f"Identified columns - Title: {title_col}, Content: {content_col}")
            
            # Extract data, handling missing columns gracefully
            file_titles = df[title_col].tolist() if title_col else [None] * len(df)
            file_contents = df[content_col].tolist() if content_col else [None] * len(df)
            
            # Process each row
            for i in range(len(df)):
                original_title = file_titles[i]
                original_content = file_contents[i]
                
                # Clean title (remove 【】 brackets and trim)
                cleaned_title = clean_title(original_title)
                
                # Check if title has more than 30 Chinese characters, if so, shorten it with Ollama
                chinese_char_count = count_chinese_chars(cleaned_title)
                if chinese_char_count > 30:
                    print(f"  Long title ({chinese_char_count} chars): {str(cleaned_title)[:50]}...")
                    
                    # Clean the title to avoid encoding issues when sending to Ollama
                    try:
                        safe_title = cleaned_title.encode('utf-8', errors='ignore').decode('utf-8')
                    except:
                        safe_title = cleaned_title  # fallback to original if encoding fails
                    
                    shortened_title = shorten_title_with_ollama(safe_title)
                    print(f"  Shortened to: {str(shortened_title)[:50]}...")
                    cleaned_title = shortened_title
                else:
                    print(f"  Title ({chinese_char_count} chars): {str(cleaned_title)[:50]}...")
                
                # Add to main lists with new auto-generated ID
                all_ids.append(current_id)
                
                # Ensure the title is properly encoded before adding to the list
                try:
                    safe_title = cleaned_title.encode('utf-8', errors='ignore').decode('utf-8')
                    all_titles.append(safe_title)
                except:
                    all_titles.append(cleaned_title)
                
                # Also ensure the content is properly encoded
                try:
                    if pd.isna(original_content):
                        all_contents.append(original_content)
                    else:
                        safe_content = str(original_content).encode('utf-8', errors='ignore').decode('utf-8')
                        all_contents.append(safe_content)
                except:
                    all_contents.append(original_content)
                
                current_id += 1
            
            print(f"Processed {len(df)} records from {file_path.name}")
            
        except UnicodeDecodeError as e:
            print(f"Unicode error processing {file_path.name}, attempting alternative approach: {str(e)}")
            # If we encounter a Unicode error, try to handle it by forcing UTF-8
            try:
                # Read with different encoding handling
                df = pd.read_excel(file_path, dtype=object, encoding='utf-8')
                print(f"Successfully read {file_path.name} with UTF-8 encoding")
                # Process this file now that it's loaded
                # Identify the required columns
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
                
                print(f"Identified columns - Title: {title_col}, Content: {content_col}")
                
                # Extract data, handling missing columns gracefully
                file_titles = df[title_col].tolist() if title_col else [None] * len(df)
                file_contents = df[content_col].tolist() if content_col else [None] * len(df)
                
                # Process each row
                for i in range(len(df)):
                    original_title = file_titles[i]
                    original_content = file_contents[i]
                    
                    # Clean title (remove 【】 brackets and trim)
                    cleaned_title = clean_title(original_title)
                    
                    # Check if title has more than 30 Chinese characters, if so, shorten it with Ollama
                    chinese_char_count = count_chinese_chars(cleaned_title)
                    if chinese_char_count > 30:
                        print(f"  Long title ({chinese_char_count} chars): {str(cleaned_title)[:50]}...")
                        
                        # Clean the title to avoid encoding issues when sending to Ollama
                        try:
                            safe_title = cleaned_title.encode('utf-8', errors='ignore').decode('utf-8')
                        except:
                            safe_title = cleaned_title  # fallback to original if encoding fails
                        
                        shortened_title = shorten_title_with_ollama(safe_title)
                        print(f"  Shortened to: {str(shortened_title)[:50]}...")
                        cleaned_title = shortened_title
                    else:
                        print(f"  Title ({chinese_char_count} chars): {str(cleaned_title)[:50]}...")
                    
                    # Add to main lists with new auto-generated ID
                    all_ids.append(current_id)
                    
                    # Ensure the title is properly encoded before adding to the list
                    try:
                        safe_title = cleaned_title.encode('utf-8', errors='ignore').decode('utf-8')
                        all_titles.append(safe_title)
                    except:
                        all_titles.append(cleaned_title)
                    
                    # Also ensure the content is properly encoded
                    try:
                        if pd.isna(original_content):
                            all_contents.append(original_content)
                        else:
                            safe_content = str(original_content).encode('utf-8', errors='ignore').decode('utf-8')
                            all_contents.append(safe_content)
                    except:
                        all_contents.append(original_content)
                    
                    current_id += 1
                
                print(f"Processed {len(df)} records from {file_path.name}")
                
            except Exception as e2:
                print(f"Still unable to process {file_path.name} after alternative approach: {str(e2)}")
                continue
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
    titles_output_file = output_dir / "zhaibian_titles_only.xlsx"
    full_output_file = output_dir / "zhaibian_full_data.xlsx"
    
    try:
        df_titles_only.to_excel(titles_output_file, index=False)
        print(f"Saved titles-only file to: {titles_output_file}")
    except PermissionError:
        alt_titles_file = output_dir / "zhaibian_titles_only_updated.xlsx"
        df_titles_only.to_excel(alt_titles_file, index=False)
        print(f"Permission denied for {titles_output_file}, saved to: {alt_titles_file}")
    
    try:
        df_full.to_excel(full_output_file, index=False)
        print(f"Saved full data file to: {full_output_file}")
    except PermissionError:
        alt_full_file = output_dir / "zhaibian_full_data_updated.xlsx"
        df_full.to_excel(alt_full_file, index=False)
        print(f"Permission denied for {full_output_file}, saved to: {alt_full_file}")
    
    print(f"Processed {len(all_ids)} total records")
    print(f"Generated IDs from {min(all_ids)} to {max(all_ids)}")
    print(f"Unique IDs in titles-only file: {df_titles_only['ID'].nunique()}")
    print(f"Unique IDs in full file: {df_full['ID'].nunique()}")

if __name__ == "__main__":
    process_zhaibian_files()