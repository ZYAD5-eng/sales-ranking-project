"""
loader.py - Reading and validating the three CSV files.

Each load_* function returns a pair:
    (dictionary, warnings)
where the dictionary is keyed by ProductID (hashing -> O(1) lookups) and
`warnings` is a list of human-readable messages about skipped records.
"""

import csv
import os


class DataLoadError(Exception):
    """Raised when a file cannot be used at all (bad structure, etc.)."""


class EmptyFileError(DataLoadError):
    """Raised when a file has no header or no data rows."""


def read_csv_rows(filepath, required_columns):
    """
    Read a CSV file and return a list of (line_number, row_dict) tuples.

    Raises:
        FileNotFoundError: the file does not exist.
        EmptyFileError:    the file is empty or contains only a header.
        DataLoadError:     a required column is missing or file unreadable.
    """
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    try:
        # utf-8-sig silently removes the BOM that Excel adds to CSV files
        with open(filepath, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise EmptyFileError(f"File is empty: {filepath}")

            reader.fieldnames = [name.strip() for name in reader.fieldnames]
            missing = [c for c in required_columns if c not in reader.fieldnames]
            if missing:
                raise DataLoadError(
                    f"{os.path.basename(filepath)}: missing column(s) "
                    f"{', '.join(missing)}"
                )

            # Line 1 is the header, so data starts at line 2
            rows = [(n, row) for n, row in enumerate(reader, start=2)]
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise DataLoadError(f"Cannot read {filepath}: {exc}") from exc

    if not rows:
        raise EmptyFileError(f"File has no data rows: {filepath}")
    return rows


def _clean_id(row):
    """Return the stripped ProductID of a row, or '' if missing."""
    return (row.get("ProductID") or "").strip()


def load_products(filepath):
    """Load products.csv -> {ProductID: ProductName}."""
    products, warnings = {}, []
    name = os.path.basename(filepath)

    for line, row in read_csv_rows(filepath, ["ProductID", "ProductName"]):
        pid = _clean_id(row)
        pname = (row.get("ProductName") or "").strip()

        if not pid:
            warnings.append(f"{name} line {line}: missing ProductID - skipped")
        elif not pname:
            warnings.append(f"{name} line {line}: empty ProductName for {pid} - skipped")
        elif pid in products:
            warnings.append(f"{name} line {line}: duplicate ProductID {pid} - skipped")
        else:
            products[pid] = pname
    return products, warnings


def load_prices(filepath):
    """Load prices.csv -> {ProductID: Price (float, >= 0)}."""
    prices, warnings = {}, []
    name = os.path.basename(filepath)

    for line, row in read_csv_rows(filepath, ["ProductID", "Price"]):
        pid = _clean_id(row)
        if not pid:
            warnings.append(f"{name} line {line}: missing ProductID - skipped")
            continue
        try:
            price = float((row.get("Price") or "").strip())
        except ValueError:
            warnings.append(f"{name} line {line}: invalid Price for {pid} - skipped")
            continue
        if price < 0 or price != price:  # negative or NaN
            warnings.append(f"{name} line {line}: negative/invalid Price for {pid} - skipped")
        elif pid in prices:
            warnings.append(f"{name} line {line}: duplicate price for {pid} - skipped")
        else:
            prices[pid] = price
    return prices, warnings


def load_sales(filepath):
    """
    Load sales.csv -> {ProductID: total QuantitySold (int, >= 0)}.

    If a ProductID appears on several lines (e.g. several sales transactions)
    the quantities are added together.
    """
    sales, warnings = {}, []
    name = os.path.basename(filepath)

    for line, row in read_csv_rows(filepath, ["ProductID", "QuantitySold"]):
        pid = _clean_id(row)
        if not pid:
            warnings.append(f"{name} line {line}: missing ProductID - skipped")
            continue
        try:
            qty = int((row.get("QuantitySold") or "").strip())
        except ValueError:
            warnings.append(f"{name} line {line}: invalid QuantitySold for {pid} - skipped")
            continue
        if qty < 0:
            warnings.append(f"{name} line {line}: negative QuantitySold for {pid} - skipped")
        else:
            sales[pid] = sales.get(pid, 0) + qty
    return sales, warnings