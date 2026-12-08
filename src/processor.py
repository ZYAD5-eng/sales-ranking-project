"""
processor.py - Merging the datasets, calculating revenue, sorting, statistics.
"""

SORT_FIELDS = {"quantity": "QuantitySold", "revenue": "Revenue"}


def merge_datasets(products, prices, sales):
    """
    Combine the three dictionaries on ProductID.

    products.csv is the master list. For every product we look up its price
    and its sales in O(1) average time using the dictionaries (hash tables).

    Rules:
      - product without a price      -> skipped (revenue cannot be computed)
      - product without a sales row  -> QuantitySold = 0 (nothing sold)
      - ID in prices/sales but not in products -> reported as orphan

    Returns (records, warnings).
    """
    records, warnings = [], []

    for pid, pname in products.items():
        if pid not in prices:
            warnings.append(f"Product {pid} ({pname}) has no price - excluded")
            continue

        quantity = sales.get(pid)
        if quantity is None:
            warnings.append(f"Product {pid} ({pname}) has no sales record - quantity set to 0")
            quantity = 0

        price = prices[pid]
        records.append({
            "ProductID": pid,
            "ProductName": pname,
            "Price": round(price, 2),
            "QuantitySold": quantity,
            "Revenue": round(price * quantity, 2),   # Revenue = Price x Quantity
        })

    for pid in prices:
        if pid not in products:
            warnings.append(f"ProductID {pid} found in prices.csv but not in products.csv - ignored")
    for pid in sales:
        if pid not in products:
            warnings.append(f"ProductID {pid} found in sales.csv but not in products.csv - ignored")

    return records, warnings


def sort_records(records, sort_by="quantity"):
    """
    Return a NEW list sorted from highest to lowest.

    sort_by: 'quantity' (default) or 'revenue'.
    Ties are broken alphabetically by ProductName so output is deterministic.
    Python's sorted() uses Timsort: O(n log n).
    """
    if sort_by not in SORT_FIELDS:
        raise ValueError(f"sort_by must be one of {list(SORT_FIELDS)}")
    field = SORT_FIELDS[sort_by]
    return sorted(records, key=lambda r: (-r[field], r["ProductName"]))


def add_ranks(sorted_records):
    """Add a 1-based 'Rank' to each record of an already sorted list."""
    return [{"Rank": i, **rec} for i, rec in enumerate(sorted_records, start=1)]


def compute_summary(records):
    """Compute the summary statistics shown to the user. Single O(n) pass."""
    if not records:
        raise ValueError("No valid records to summarise")

    best_seller = max(records, key=lambda r: r["QuantitySold"])
    top_revenue = max(records, key=lambda r: r["Revenue"])

    return {
        "num_products": len(records),
        "total_units": sum(r["QuantitySold"] for r in records),
        "total_revenue": round(sum(r["Revenue"] for r in records), 2),
        "best_selling": best_seller,
        "highest_revenue": top_revenue,
    }