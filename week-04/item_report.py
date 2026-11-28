


import os
import sys

import sales_tools


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(SCRIPT_DIR, "raw_sales_week2.txt")
LEGACY_PATH = os.path.join(SCRIPT_DIR, "module-02", "data", "raw_sales.txt")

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
    """যেকোনো একটা ঘর ধরে টাকা আর সংখ্যা জমা করে।"""

    totals = {}
    counts = {}

    for rec in records:
        name = rec[key]
        totals[name] = totals.get(name, 0.0) + rec["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def main():
    path = PATH if os.path.isfile(PATH) else LEGACY_PATH
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Sales data file not found. Tried '{PATH}' and '{LEGACY_PATH}'."
        )

    lines = read_lines(path)

    # প্রতিটা লাইন এখন একটা dictionary
    records = []
    cancelled = 0

    for raw in lines:
        rec = parse_record(raw)

        if rec["status"] == "cancelled":
            cancelled = cancelled + 1
            continue

        records.append(rec)

    print(f"মোট লাইন: {len(lines)}টা  ·  বাতিল: {cancelled}টা  ·  হিসাবে: {len(records)}টা")
    print()

    # ---------- পণ্য ধরে হিসাব ----------
    print("পণ্য ধরে হিসাব")

    totals, counts = totals_by(records, "item_name")

    for name in sorted(totals):
        print(f"   {name:<22} {counts[name]}টা   {sales_tools.taka(totals[name])}")

    print(f"   {'সব মিলিয়ে':<22} {len(records)}টা   {sales_tools.taka(sum(totals.values()))}")
    print()

    # ---------- সবচেয়ে বেশি বিক্রি হওয়া পণ্য ----------
    best_item = ""
    best_money = 0.0

    for item in totals:
        if totals[item] > best_money:
            best_money = totals[item]
            best_item = item

    print(f"সবচেয়ে বেশি বিক্রি: {best_item} — {sales_tools.taka(best_money)} ({counts[best_item]}টা অর্ডার)")


if __name__ == "__main__":
    main()
