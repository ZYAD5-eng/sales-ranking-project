"""
reporter.py - Writing report.csv and printing results to the console.
"""

import csv
import os

REPORT_COLUMNS = ["Rank", "ProductID", "ProductName", "Price", "QuantitySold", "Revenue"]


def write_report(records, output_path):
    """Write the ranked records to a CSV file (creating the folder if needed)."""
    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    try:
        with open(output_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=REPORT_COLUMNS)
            writer.writeheader()
            for rec in records:
                row = dict(rec)
                row["Price"] = f"{rec['Price']:.2f}"
                row["Revenue"] = f"{rec['Revenue']:.2f}"
                writer.writerow(row)
    except OSError as exc:
        raise OSError(f"Cannot write report '{output_path}': {exc}") from exc


def print_table(records, limit=0):
    """Print a formatted table (limit=0 means all rows)."""
    shown = records[:limit] if limit else records
    header = f"{'Rank':>4}  {'ID':<6} {'Product':<24} {'Price':>9} {'Qty':>6} {'Revenue':>12}"
    print(header)
    print("-" * len(header))
    for r in shown:
        print(f"{r['Rank']:>4}  {r['ProductID']:<6} {r['ProductName'][:24]:<24} "
              f"{r['Price']:>9,.2f} {r['QuantitySold']:>6,} {r['Revenue']:>12,.2f}")


def print_summary(summary):
    """Print the summary statistics."""
    best, top = summary["best_selling"], summary["highest_revenue"]
    print("\n" + "=" * 52)
    print("SUMMARY STATISTICS")
    print("=" * 52)
    print(f"Number of products     : {summary['num_products']}")
    print(f"Total units sold       : {summary['total_units']:,}")
    print(f"Total revenue          : {summary['total_revenue']:,.2f}")
    print(f"Best-selling product   : {best['ProductName']} ({best['QuantitySold']:,} units)")
    print(f"Highest revenue product: {top['ProductName']} ({top['Revenue']:,.2f})")
    print("=" * 52)


def print_warnings(warnings):
    """Print data-quality warnings, if any."""
    if not warnings:
        return
    print(f"\n{len(warnings)} data warning(s):")
    for message in warnings:
        print(f"  [!] {message}")