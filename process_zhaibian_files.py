import pandas as pd
import re
import os
from pathlib import Path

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

def process_zhaibian_files():
    """
    Process all zhaibian*.xlsx files in the '耳尖摘编知识库' directory
    Extract content, clean titles, and create output files with auto-generated IDs starting from 200000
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
                
                # Add to main lists with new auto-generated ID
                all_ids.append(current_id)
                all_titles.append(cleaned_title)
                all_contents.append(original_content)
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