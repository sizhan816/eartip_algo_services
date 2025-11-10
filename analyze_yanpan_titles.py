import pandas as pd
from pathlib import Path

def analyze_yanpan_titles():
    """
    Analyze titles in yanpan files to identify patterns like '本时段热点舆情总结'
    """
    source_dir = Path("耳尖摘编知识库")
    yanpan_files = list(source_dir.glob("yanpan*.xlsx"))
    
    all_titles = []
    
    for file_path in yanpan_files:
        print(f"\nAnalyzing {file_path.name}...")
        df = pd.read_excel(file_path)
        
        # Get the '标题' column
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
            print(f"Available columns: {list(df.columns)}")
    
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
        # Look for titles that seem to be pattern-based
        if any(pattern in title for pattern in ['本时段', '周研判', '约稿', '风险研判', '相关舆情']):
            pattern_titles.append(title)
    
    print(f"\nPattern-based titles identified:")
    for title in sorted(pattern_titles):
        count = title_counts[title]
        print(f"  {count}x: {title}".encode('utf-8', errors='ignore').decode('utf-8'))

if __name__ == "__main__":
    analyze_yanpan_titles()