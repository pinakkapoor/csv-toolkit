#!/usr/bin/env python3
"""
csv-toolkit: quick csv cleaning from the command line

usage:
    python csv_toolkit.py clean data.csv -o cleaned.csv
    python csv_toolkit.py info data.csv
    python csv_toolkit.py dedup data.csv --columns name,email
    python csv_toolkit.py split data.csv --rows 1000
"""

import argparse
import csv
import os
import sys
from collections import Counter
from datetime import datetime

from validators import infer_types, check_nulls, find_duplicates


def cmd_info(args):
    """print summary info about a csv file"""
    with open(args.file, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames

    print(f'file:     {args.file}')
    print(f'rows:     {len(rows):,}')
    print(f'columns:  {len(headers)}')
    print(f'size:     {os.path.getsize(args.file) / 1024:.1f} KB')
    print()

    # column info
    print(f'{"column":30s}  {"type":10s}  {"nulls":>8}  {"unique":>8}  {"sample"}')
    print('-' * 85)

    for col in headers:
        values = [row[col] for row in rows]
        non_null = [v for v in values if v.strip()]
        null_count = len(values) - len(non_null)
        unique_count = len(set(non_null))
        col_type = infer_types(non_null)
        sample = non_null[0][:30] if non_null else ''

        null_pct = f'{null_count} ({null_count/len(values)*100:.0f}%)' if null_count else '0'
        print(f'{col[:30]:30s}  {col_type:10s}  {null_pct:>8}  {unique_count:>8}  {sample}')


def cmd_clean(args):
    """basic cleaning: strip whitespace, remove empty rows, standardize nulls"""
    with open(args.file, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames

    cleaned = []
    removed = 0

    for row in rows:
        # strip whitespace from all values
        row = {k: v.strip() for k, v in row.items()}

        # standardize null representations
        for k, v in row.items():
            if v.lower() in ('null', 'none', 'n/a', 'na', 'nan', '-', ''):
                row[k] = ''

        # skip completely empty rows
        if all(v == '' for v in row.values()):
            removed += 1
            continue

        cleaned.append(row)

    output = args.output or args.file.replace('.csv', '_cleaned.csv')
    with open(output, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(cleaned)

    print(f'cleaned {len(rows)} rows → {len(cleaned)} rows')
    print(f'removed {removed} empty rows')
    print(f'saved to {output}')


def cmd_dedup(args):
    """remove duplicate rows"""
    with open(args.file, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames

    key_cols = args.columns.split(',') if args.columns else headers
    seen = set()
    unique_rows = []
    dupes = 0

    for row in rows:
        key = tuple(row[c] for c in key_cols)
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        unique_rows.append(row)

    output = args.output or args.file.replace('.csv', '_deduped.csv')
    with open(output, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(unique_rows)

    print(f'found {dupes} duplicates (key: {", ".join(key_cols)})')
    print(f'{len(rows)} → {len(unique_rows)} rows')
    print(f'saved to {output}')


def cmd_split(args):
    """split a large csv into smaller chunks"""
    with open(args.file, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames

    chunk_size = args.rows
    basename = os.path.splitext(args.file)[0]
    chunks = 0

    for i in range(0, len(rows), chunk_size):
        chunk = rows[i:i + chunk_size]
        outfile = f'{basename}_part{chunks + 1}.csv'
        with open(outfile, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(chunk)
        print(f'  {outfile}: {len(chunk)} rows')
        chunks += 1

    print(f'split {len(rows)} rows into {chunks} files of {chunk_size} rows each')


def main():
    parser = argparse.ArgumentParser(description='csv toolkit')
    sub = parser.add_subparsers(dest='command')

    p_info = sub.add_parser('info', help='show csv summary')
    p_info.add_argument('file')

    p_clean = sub.add_parser('clean', help='basic cleaning')
    p_clean.add_argument('file')
    p_clean.add_argument('-o', '--output', help='output file')

    p_dedup = sub.add_parser('dedup', help='remove duplicates')
    p_dedup.add_argument('file')
    p_dedup.add_argument('--columns', '-c', help='columns to check (comma-separated)')
    p_dedup.add_argument('-o', '--output')

    p_split = sub.add_parser('split', help='split into chunks')
    p_split.add_argument('file')
    p_split.add_argument('--rows', '-r', type=int, default=1000)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return

    {'info': cmd_info, 'clean': cmd_clean, 'dedup': cmd_dedup, 'split': cmd_split}[args.command](args)


if __name__ == '__main__':
    main()
