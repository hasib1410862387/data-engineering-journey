
#!/usr/bin/env python3
"""
Class 8 — JSON Sales Report
"""

import os
import json

from item_report import PATH, LEGACY_PATH, read_lines, parse_record, totals_by

# File paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "report_week2.json")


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
            cancelled += 1
            continue

        records.append(rec)

    # ---------- Calculate report data ----------

    grand_total = sum(rec["amount"] for rec in records)

    item_totals, item_counts = totals_by(records, "item_name")
    date_totals, _ = totals_by(records, "order_date")

    # Find the top-selling item
    top_item_name = max(item_totals, key=item_totals.get)

    top_item = {
        "item_name": top_item_name,
        "orders": item_counts[top_item_name],
        "total_amount": item_totals[top_item_name]
    }

    # ---------- Build JSON report ----------

    report = {
        "company": "ThelaGari",
        "week": "2026-10-12 → 2026-10-18",
        "counted": len(records),
        "cancelled": cancelled,
        "grand_total": grand_total,
        "top_item": top_item,
        "by_item": dict(sorted(item_totals.items())),
        "by_date": dict(sorted(date_totals.items()))
    }

    # ---------- Write JSON file ----------

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    print("JSON রিপোর্ট লেখা হয়েছে: output/report_week2.json")

    # ---------- Read JSON file again ----------

    with open(OUTPUT_PATH, "r", encoding="utf-8") as fh:
        report = json.load(fh)

    print()
    print(type(report["grand_total"]))
    print(report["top_item"]["item_name"])


if __name__ == "__main__":
    main()
