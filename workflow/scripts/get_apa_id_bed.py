#!/usr/bin/env python3

import pandas as pd
import numpy as np
import argparse
import sys

def main(utr_bed_path, tx2apa_path, out_path):
    """
    Replace Name field in QAPA's 3'UTR BED annotation file with the APA_ID.
    
    This script reads a BED file containing UTR regions and merges it with
    a transcript-to-APA ID mapping file. The output is a BED file with
    APA_IDs replacing transcript names in the name field
    
    Parameters
    ----------
    utr_bed_path : str
        Path to input BED file with UTR regions (7 columns: chrom, start, end, 
        name, score, strand, gene_id)
    tx2apa_path : str
        Path to transcript-to-APA mapping file (TSV with 'Transcript_ID' and 
        'APA_ID' columns)
    out_path : str
        Path to output BED file
    """
    # Read UTR BED file
    try:
        utr_bed = pd.read_csv(
            utr_bed_path,
            sep="\t",
            names=["chrom", "start", "end", "name", "score", "Strand", "gene_id"],
            dtype=np.string_
        )
    except AttributeError:
        # catch AttributeError: `np.string_` was removed in the NumPy 2.0 release. Use `np.bytes_` instead.
         utr_bed = pd.read_csv(
            utr_bed_path,
            sep="\t",
            names=["chrom", "start", "end", "name", "score", "Strand", "gene_id"],
            dtype=str
            )       

    # Read transcript-to-APA mapping
    tx2apa = pd.read_csv(tx2apa_path, sep="\t")

    # Strip bedtools suffix from transcript IDs
    tx2apa.loc[:, "name"] = tx2apa["Transcript_ID"].str.split("::", expand=True)[0]
    # Strip '(+)' or '(-)' suffix if present
    tx2apa.loc[:, "name"] = tx2apa["name"].str.split("(", expand=True)[0]

    # Merge and replace transcript names with APA IDs
    utr_bed = utr_bed.merge(tx2apa, how="left", on="name")
    utr_bed = utr_bed[["chrom", "start", "end", "APA_ID", "score", "Strand", "gene_id"]]
    
    # Write output
    utr_bed.to_csv(out_path, sep="\t", index=False, header=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="Replace QAPA build 3'UTR BED 'name' field with APA_ID",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
    %(prog)s utrs.bed tx2apa.tsv output.bed

Input formats:
    UTR BED file: 7-column BED format (chrom, start, end, name, score, strand, gene_id)
    Mapping file: TSV with at least 'Transcript_ID' and 'APA_ID' columns (produced by workflow/scripts/generate_tx2apaid_tbls.py)
        """
    )
    
    parser.add_argument(
        'utr_bed',
        metavar='UTR_BED',
        help='Input QAPA build UTR3 BED file'
    )
    
    parser.add_argument(
        'tx2apa',
        metavar='TX2APA',
        help='Transcript-to-APA mapping file (TSV format)'
    )
    
    parser.add_argument(
        'output',
        metavar='OUTPUT',
        help='Output BED file path'
    )
    
    if len(sys.argv) == 1:
        parser.print_help()
        parser.exit()

    args = parser.parse_args()
    
    main(args.utr_bed, args.tx2apa, args.output)
