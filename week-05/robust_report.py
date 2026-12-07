#!/usr/bin/env python3
"""Module 5 - Level 1: robust CSV validation and reporting."""

import csv
import logging
from collections import defaultdict
from datetime import date
from pathlib import Path


# The input CSV is expected beside this script, inside week-05/.
BASE_DIR = Path(__file__).resolve().parent
PATH = BASE_DIR / "sales_week3_dirty.csv"
OUTDIR = BASE_DIR / "output"

COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status",
]
PAYMENTS = {"bkash", "nagad", "rocket", "card", "cash on delivery"}


# ========== Exceptions ==========
class BadRecordError(Exception):
    """Parent exception for a row that cannot be used."""


class MissingFieldError(BadRecordError):
    """A required field or column is missing."""


class BadValueError(BadRecordError):
    """A field contains an invalid value."""


class DuplicateOrderError(BadRecordError):
    """An order ID has already been accepted."""


# ========== Logging ==========
def setup_logging():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("thelagari.week5")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Avoid adding duplicate handlers if this function is called again.
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(levelname)s  %(message)s"
    )

    file_handler = logging.FileHandler(
        OUTDIR / "pipeline.log", mode="w", encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    screen_handler = logging.StreamHandler()
    screen_handler.setLevel(logging.WARNING)
    screen_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(screen_handler)

    return logger


log = setup_logging()


# ========== Row validation ==========
def parse_row(row, seen_ids):
    """Return a clean record, or raise a BadRecordError child."""

    if len(row) != 8:
        raise MissingFieldError(f"expected 8 columns, got {len(row)}")

    record = dict(zip(COLUMNS, (value.strip() for value in row)))

    if not record["order_id"]:
        raise MissingFieldError("order_id is empty")

    if not record["customer_name"]:
        raise MissingFieldError("customer_name is empty")

    if record["order_id"] in seen_ids:
        raise DuplicateOrderError(
            f"order_id {record['order_id']} appears twice"
        )

    try:
        parsed_date = date.fromisoformat(record["order_date"])
        if parsed_date.isoformat() != record["order_date"]:
            raise ValueError
    except ValueError:
        raise BadValueError(f"bad date: {record['order_date']!r}") from None

    quantity_text = record["quantity"]
    try:
        quantity_number = float(quantity_text)
        if not quantity_number.is_integer():
            raise ValueError
        quantity = int(quantity_number)
    except ValueError:
        raise BadValueError(
            f"quantity is not a whole number: {quantity_text!r}"
        ) from None

    if quantity <= 0:
        raise BadValueError(
            f"quantity is zero or negative: {quantity_text}"
        )

    amount_text = record["amount"]
    try:
        amount = float(amount_text)
    except ValueError:
        raise BadValueError(
            f"amount is not a number: {amount_text!r}"
        ) from None

    payment = record["payment"].lower()
    if payment not in PAYMENTS:
        raise BadValueError(f"unknown payment method: {record['payment']!r}")

    record["quantity"] = quantity
    record["amount"] = amount
    record["payment"] = payment
    return record


# ========== Level 1 ==========
def level_1():
    if not PATH.exists():
        raise FileNotFoundError(
            f"Could not find {PATH}. Put sales_week3_dirty.csv beside this script."
        )

    with PATH.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))

    data_rows = rows[1:]
    records = []
    rejected = []
    seen_ids = set()

    for line_no, row in enumerate(data_rows, start=2):
        try:
            record = parse_row(row, seen_ids)
        except BadRecordError as error:
            error_type = type(error).__name__
            reason = str(error)
            rejected.append((line_no, error_type, reason))
            log.error("Line %s rejected - %s: %s", line_no, error_type, reason)
        else:
            records.append(record)
            seen_ids.add(record["order_id"])

    # Save rejected rows.
    rejected_path = OUTDIR / "rejected.csv"
    with rejected_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["line_no", "error_type", "reason"])
        writer.writerows(rejected)

    # Calculate sales by payment, excluding cancelled orders.
    totals = defaultdict(float)
    for record in records:
        if record["status"].lower() != "cancelled":
            totals[record["payment"]] += record["amount"]

    grand_total = round(sum(totals.values()), 2)
    cancelled_count = sum(
        record["status"].lower() == "cancelled" for record in records
    )
    failure_rate = (len(rejected) / len(data_rows) * 100) if data_rows else 0

    print("=" * 60)
    print("  Level 1 - ThelaGari week 3")
    print("=" * 60)
    print(f"  Total rows     : {len(data_rows)}")
    print(
        f"  Good rows      : {len(records)}  "
        f"(of which cancelled: {cancelled_count})"
    )
    print(f"  Rejected rows  : {len(rejected)}")
    print(f"  Sales amount   : Tk {grand_total:.2f}   (cancelled not counted)")

    print("\n  Rejected")
    for line_no, error_type, reason in rejected:
        print(f"   line {line_no:>3}  {error_type:<20} {reason}")

    print("\n  Sales by payment")
    for payment in sorted(totals):
        print(f"   {payment:<18} Tk {totals[payment]:.2f}")

    print(f"\n  Failure rate   : {failure_rate:.1f}%  (limit 5%)", end="")
    if failure_rate > 5:
        print(" -> ABOVE LIMIT - check before publishing")
        log.warning(
            "Failure rate %.1f%% is above the 5%% limit", failure_rate
        )
    else:
        print(" -> within limit")

    print("=" * 60)
    return grand_total


if __name__ == "__main__":
    level_1()
