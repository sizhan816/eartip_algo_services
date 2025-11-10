import pandas as pd
from pathlib import Path

def analyze_zhaibian_titles():
    """
    Analyze titles in zhaibian files to identify patterns like in yanpan files
    """
    source_dir = Path("耳尖摘编知识库")
    zhaibian_files = list(source_dir.glob("zhaibian*.xlsx"))
    
    all_titles = []
    
    for file_path in zhaibian_files:
        print(f"\nAnalyzing {file_path.name}...")
        df = pd.read_excel(file_path)
        
        # Check available columns
        print(f"Available columns: {list(df.columns)}")
        
        # Get the '标题' column if it exists
        if '标题' in df.columns:
            titles = df['标题'].tolist()
            print(f"Found {len(titles)} titles in {file_path.name}")
            
            # Print first few and last few titles to identify patterns
            print(f"First 5 titles:")
            for i, title in enumerate(titles[:5]):
                print(f"  {i+1}: {title}")
            
            print(f"Last 5 titles:")
            for i, title in enumerate(titles[-5:], len(titles)-4):
                print(f"  {i}: {title}")
            
            all_titles.extend(titles)
        else:
            print(f"ERROR: '标题' column not found in {file_path.name}")
            if len(df.columns) > 0:
                # Use the first column as a fallback
                first_col_name = df.columns[0]
                print(f"Using first column '{first_col_name}' as title column")
                titles = df[first_col_name].tolist()
                all_titles.extend(titles)
    
    # Get unique titles and look for patterns
    print(f"\nAnalyzing patterns in {len(all_titles)} total titles...")
    
    # Count unique titles
    from collections import Counter
    title_counts = Counter(str(title) for title in all_titles if pd.notna(title))
    
    print("\nMost common titles:")
    for title, count in title_counts.most_common(20):
        if count > 1:  # Only show titles that appear more than once
            print(f"  {count}x: {title}")
    
    # Look specifically for pattern-based titles
    pattern_titles = []
    for title in set(str(title) for title in all_titles if pd.notna(title)):
        # Look for titles that seem to be pattern-based like in yanpan files
        if any(pattern in title for pattern in ['本时段', '周研判', '约稿', '风险研判', '相关舆情', '总结', '概括', '汇编']):
            pattern_titles.append(title)
    
    print(f"\nPotential pattern-based titles identified:")
    for title in sorted(pattern_titles):
        count = title_counts[title]
        print(f"  {count}x: {title}")

if __name__ == "__main__":
    analyze_zhaibian_titles()