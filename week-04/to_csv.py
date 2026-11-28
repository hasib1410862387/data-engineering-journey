
#!/usr/bin/env python3
"""
Class 8 — Clean CSV and Item Summary
"""

import os
import sys
import csv

import sales_tools

# Make Bengali output work reliably in Windows terminals.
if hasattr(sys.stdout, "reconfigure"):
    sys.std
CLEAN_PATH = os.path.join(OUTPUT_DIR, "sales_week2_clean.csv")
SUMMARY_PATH = os.path.join(OUTPUT_DIR, "item_summary.csv")

# CSV column names
COLUMNS = ["order_id", "order_date", "customer_name", "item_name",
           "quantity", "amount", "payment", "status"]


def read_lines(path):
    with open(path, encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip()]


def parse_record(raw):
    """একটা কাঁচা লাইনকে পরিষ্কার dictionary বানিয়ে ফেরত দেয়।"""
    parts = raw.split(";")

    if len(parts) != len(COLUMNS):
        raise ValueError(
            f"Expected {len(COLUMNS)} fields separated by ';', got {len(parts)}"
        )

    return {
        "order_id":      sales_tools.clean_id(parts[0]),
        "order_date":    parts[1].strip(),
        "customer_name": sales_tools.clean_name(parts[2]),
        "item_name":     parts[3].strip(),
        "quantity":      int(parts[4].strip()),
        "amount":        sales_tools.clean_amount(parts[5]),
        "payment":       " ".join(parts[6].strip().lower().split()),
        "status":        parts[7].strip().lower(),
    }


def totals_by(records, key):
    """একটা নির্দিষ্ট ঘর ধরে টাকা আর সংখ্যা জমা করে।"""

    totals = {}
    counts = {}

    for rec in records:
        name = rec[key]
        totals[name] = totals.get(name, 0.0) + rec["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def main():

    # ---------- Read and clean raw data ----------

    path = PATH if os.path.isfile(PATH) else LEGACY_PATH

    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Sales data file not found. Tried '{PATH}' and '{LEGACY_PATH}'."
        )

    lines = read_lines(path)

    records = []
    cancelled = 0

    for raw in lines:
        rec = parse_record(raw)
        if rec["status"] == "cancelled":
            cancelled = cancelled + 1
            continue

        records.append(rec)

    # ---------- Create output directory ----------

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ---------- File 1: Clean sales CSV ----------

    with open(CLEAN_PATH, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)

        writer.writeheader()
        writer.writerows(records)

    print(f"লেখা হলো: week-04/output/sales_week2_clean.csv  ({len(records)}টা সারি + হেডার)")

    # ---------- File 2: Item summary CSV ---------
