"""
Product Sales Ranking and Revenue Analysis System
=================================================
Reads products.csv, prices.csv and sales.csv, merges them on ProductID
(using dictionaries / hashing), computes revenue, ranks the products,
writes report.csv and prints summary statistics.

Usage:
    python main.py                       # asks how to sort (or uses quantity)
    python main.py --sort-by revenue
    python main.py --top 10 --output output/report.csv
    python main.py --data-dir data_errors_demo   # error-handling demo
"""

import argparse
import os
import sys

from src.loader import (DataLoadError, load_prices, load_products, load_sales)
from src.processor import (add_ranks, compute_summary, merge_datasets, sort_records)
from src.reporter import print_summary, print_table, print_warnings, write_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def parse_args():
    parser = argparse.ArgumentParser(description="Product Sales Ranking and Revenue Analysis")
    parser.add_argument("--data-dir", default=os.path.join(BASE_DIR, "data"),
                        help="folder containing the three CSV files")
    parser.add_argument("--output", default=os.path.join(BASE_DIR, "output", "report.csv"),
                        help="path of the report file to create")
    parser.add_argument("--sort-by", choices=["quantity", "revenue"],
                        help="ranking criterion (default: quantity)")
    parser.add_argument("--top", type=int, default=0,
                        help="show only the top N rows on screen (report.csv always has all)")
    return parser.parse_args()


def choose_sort_key(cli_choice):
    """Use the command-line choice, else ask interactively, else default."""
    if cli_choice:
        return cli_choice
    if sys.stdin.isatty():
        print("Sort products by:\n  1) Quantity sold (default)\n  2) Revenue")
        return "revenue" if input("Choose 1 or 2: ").strip() == "2" else "quantity"
    return "quantity"


def run(args):
    """Main workflow. Returns a process exit code."""
    all_warnings = []

    # Step 1 - load the three files into dictionaries
    products, w = load_products(os.path.join(args.data_dir, "products.csv"))
    all_warnings += w
    prices, w = load_prices(os.path.join(args.data_dir, "prices.csv"))
    all_warnings += w
    sales, w = load_sales(os.path.join(args.data_dir, "sales.csv"))
    all_warnings += w

    # Step 2 - merge on ProductID and calculate revenue
    records, w = merge_datasets(products, prices, sales)
    all_warnings += w
    if not records:
        print("Error: no valid records after merging; nothing to report.")
        print_warnings(all_warnings)
        return 1

    # Step 3 - sort and rank
    sort_by = choose_sort_key(args.sort_by)
    ranked = add_ranks(sort_records(records, sort_by))

    # Step 4 - output
    print(f"\nRanking by {sort_by.upper()} (highest first)\n")
    print_table(ranked, args.top)
    print_summary(compute_summary(records))
    write_report(ranked, args.output)
    print(f"\nReport saved to: {args.output}")
    print_warnings(all_warnings)
    return 0


def main():
    args = parse_args()
    try:
        sys.exit(run(args))
    except FileNotFoundError as exc:
        print(f"Error: {exc}")
    except DataLoadError as exc:          # includes EmptyFileError
        print(f"Data error: {exc}")
    except OSError as exc:
        print(f"File error: {exc}")
    sys.exit(1)


if __name__ == "__main__":
    main()