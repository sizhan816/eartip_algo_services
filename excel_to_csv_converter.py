#!/usr/bin/env python3
"""
Excel to CSV Converter

This script converts Excel files (.xlsx, .xls) to CSV format.
It can handle single files or all Excel files in a directory.
"""

import pandas as pd
import os
import sys
from pathlib import Path


def convert_single_excel_to_csv(excel_path, output_path=None):
    """
    Convert a single Excel file to CSV
    
    Args:
        excel_path (str or Path): Path to the Excel file
        output_path (str or Path, optional): Output CSV file path. If None, will use the same name as Excel file
    
    Returns:
        str: Path to the created CSV file
    """
    excel_path = Path(excel_path)
    
    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found: {excel_path}")
    
    if output_path is None:
        output_path = excel_path.with_suffix('.csv')
    else:
        output_path = Path(output_path)
    
    # Read the Excel file
    df = pd.read_excel(excel_path, sheet_name=0)  # Use first sheet by default
    
    # Write to CSV
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"Successfully converted '{excel_path}' to '{output_path}'")
    return str(output_path)


def convert_directory_excel_to_csv(directory_path, output_dir=None):
    """
    Convert all Excel files in a directory to CSV
    
    Args:
        directory_path (str or Path): Path to directory containing Excel files
        output_dir (str or Path, optional): Output directory. If None, will use the same directory as source
    
    Returns:
        list: List of paths to created CSV files
    """
    directory_path = Path(directory_path)
    
    if not directory_path.exists() or not directory_path.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory_path}")
    
    if output_dir is None:
        output_dir = directory_path
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all Excel files in the directory
    excel_files = list(directory_path.glob('*.xlsx')) + list(directory_path.glob('*.xls'))
    
    if not excel_files:
        print(f"No Excel files found in directory: {directory_path}")
        return []
    
    csv_paths = []
    for excel_file in excel_files:
        csv_path = output_dir / f"{excel_file.stem}.csv"
        try:
            convert_single_excel_to_csv(excel_file, csv_path)
            csv_paths.append(str(csv_path))
        except Exception as e:
            print(f"Error converting {excel_file}: {e}")
    
    return csv_paths


def main():
    """Main function to handle command line arguments"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python excel_to_csv_converter.py <excel_file_path>")
        print("  python excel_to_csv_converter.py <excel_file_path> <output_csv_path>")
        print("  python excel_to_csv_converter.py <directory_path>")
        print("  python excel_to_csv_converter.py <directory_path> <output_directory_path>")
        print("\nExample:")
        print("  python excel_to_csv_converter.py data.xlsx")
        print("  python excel_to_csv_converter.py data.xlsx output.csv")
        print("  python excel_to_csv_converter.py ./excel_files/")
        print("  python excel_to_csv_converter.py ./excel_files/ ./csv_output/")
        sys.exit(1)
    
    input_path = Path(sys.argv[1])
    
    if input_path.is_file() and input_path.suffix.lower() in ['.xlsx', '.xls']:
        # Convert single file
        if len(sys.argv) == 2:
            # Use same name with .csv extension
            convert_single_excel_to_csv(input_path)
        elif len(sys.argv) == 3:
            # Use specified output path
            output_path = Path(sys.argv[2])
            convert_single_excel_to_csv(input_path, output_path)
        else:
            print("Invalid number of arguments for single file conversion")
            sys.exit(1)
    elif input_path.is_dir():
        # Convert all Excel files in directory
        if len(sys.argv) == 2:
            # Convert in same directory
            convert_directory_excel_to_csv(input_path)
        elif len(sys.argv) == 3:
            # Convert to specified output directory
            output_dir = Path(sys.argv[2])
            convert_directory_excel_to_csv(input_path, output_dir)
        else:
            print("Invalid number of arguments for directory conversion")
            sys.exit(1)
    else:
        print(f"Invalid input: {input_path} is not an Excel file or directory")
        sys.exit(1)


if __name__ == "__main__":
    main()