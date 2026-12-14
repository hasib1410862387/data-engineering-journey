#!/usr/bin/env python3
"""Module 6 - Level 1: command-line sales reporting."""

import argparse
import csv
import logging
from collections import defaultdict
from datetime import date
from pathlib import Path


PAYMENTS = {"bkash", "nagad", "rocket", "card", "cash on delivery"}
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


class BadRecordError(Exception):
    """Base exception for a CSV row that cannot be used."""


class MissingFieldError(BadRecordError):
    """A required field or column is missing."""


class BadValueError(BadRecordError):
    """A field contains an invalid value."""


def parse_row(row):
    """Validate one CSV row and return its normalized record."""
    if len(row) != len(COLUMNS):
        raise MissingFieldError(
            f"expected 8 fields, got {len(row)}"
        )

    record = dict(zip(COLUMNS, (value.strip() for value in row)))

    if not record["order_id"]:
        raise MissingFieldError("order_id is empty")

    if not record["customer_name"]:
        raise MissingFieldError("customer_name is empty")

    try:
        parsed_date = date.fromisoformat(record["order_date"])
        if parsed_date.isoformat() != record["order_date"]:
            raise ValueError
    except ValueError:
        raise BadValueError(
            f"bad date: {record['order_date']!r}"
        ) from None

    quantity_text = record["quantity"]
    try:
        quantity_number = float(quantity_text)
        if not quantity_number.is_integer():
            raise ValueError
        quantity = int(quantity_number)
    except ValueError:
        raise BadValueError(
            f"quantity is not a number: {quantity_text!r}"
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
        raise BadValueError(
            f"unknown payment method: {record['payment']!r}"
        )

    record["quantity"] = quantity
    record["amount"] = amount
    record["payment"] = payment
    record["status"] = record["status"].lower()
    return record
