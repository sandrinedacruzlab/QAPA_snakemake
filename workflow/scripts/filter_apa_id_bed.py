#!/usr/bin/env python3
"""
Filter a BED file by keeping only rows where the 'name' field (4th column)
matches IDs from a provided ID file.
"""

import argparse
import pandas as pd
import sys


def load_ids(id_file, id_column=None):
    """
    Load IDs from either a text file (one per line) or TSV file with APA_ID column.
    
    Parameters:
    -----------
    id_file : str
        Path to the ID file. File suffix ('.tsv') is used to determine the expected format
    id_column : str, optional
        Column name containing IDs in TSV file (default: 'APA_ID')
    
    Returns:
    --------
    set
        Set of IDs to filter for
    """
    # Check file suffix to determine input type
    if id_file.endswith('.tsv'):
        # Read as TSV file
        print(f"Info: Reading as TSV file")
        df = pd.read_csv(id_file, sep='\t')
        
        # Determine which column to use
        if id_column:
            if id_column not in df.columns:
                raise ValueError(f"Column '{id_column}' not found in {id_file}")
            ids = set(df[id_column].astype(str))
            print(f"Info: Using column '{id_column}'")
        elif 'APA_ID' in df.columns:
            ids = set(df['APA_ID'].astype(str))
            print(f"Info: Using 'APA_ID' column")
        else:
            raise ValueError(
                f"No 'APA_ID' column found in {id_file}. "
                f"Please specify --id-column or ensure file contains 'APA_ID' column."
            )
    else:
        # Read as text file (one ID per line)
        print(f"Info: Reading as text file (one ID per line)")
        with open(id_file, 'r') as f:
            ids = set(line.strip() for line in f if line.strip())
    
    return ids


def filter_bed_by_ids(bed_file, ids, output_file):
    """
    Filter BED file by keeping rows where the name field matches provided IDs.
    
    Parameters:
    -----------
    bed_file : str
        Path to input BED file
    ids : set
        Set of IDs to keep
    output_file : str
        Path to output filtered BED file
    """
    # Read BED file (no header, tab-separated)
    bed_df = pd.read_csv(bed_file, sep='\t', header=None)
    
    # Filter by 4th column (index 3, the 'name' field)
    filtered_df = bed_df[bed_df.iloc[:, 3].astype(str).isin(ids)]
    
    # Write output (no header, no index, tab-separated)
    filtered_df.to_csv(output_file, sep='\t', header=False, index=False)
    
    # Print summary
    print(f"Input BED file: {bed_file}")
    print(f"Total rows in input: {len(bed_df)}")
    print(f"Number of IDs to filter: {len(ids)}")
    print(f"Rows after filtering: {len(filtered_df)}")
    print(f"Output written to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Filter QAPA build annotation BED file by APA IDs from a text or TSV file.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using a text file with one ID per line
  %(prog)s input.bed ids.txt output.bed
  
  # Using a TSV file with 'APA_ID' column
  %(prog)s input.bed ids.tsv output.bed
  
  # Using a TSV file with custom column name
  %(prog)s input.bed ids.tsv output.bed --id-column gene_id
        """
    )
    
    parser.add_argument(
        'bed_file',
        help='Input BED file to filter (containing ID in the Name (4th) field). Usually, this is output of get_apa_id_bed.py'
    )
    
    parser.add_argument(
        'id_file',
        help='File containing IDs (text file with one ID per line, or TSV with APA_ID column)'
    )
    
    parser.add_argument(
        'output_file',
        help='Output path for filtered BED file'
    )
    
    parser.add_argument(
        '--id-column',
        default=None,
        help='Column name containing IDs in TSV file (default: auto-detect or use "APA_ID")'
    )

    if len(sys.argv) == 1:
        parser.print_help()
        parser.exit()
    
    args = parser.parse_args()
    
    try:
        # Load IDs from file
        ids = load_ids(args.id_file, args.id_column)
        
        if len(ids) == 0:
            print("Warning: No IDs found in ID file!", file=sys.stderr)
            sys.exit(1)
        
        # Filter BED file
        filter_bed_by_ids(args.bed_file, ids, args.output_file)
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()