
"""Module 5 - Level 2: the ETL job rebuilt with classes."""

import csv
from collections import defaultdict
from abc import ABC, abstractmethod
from pathlib import Path

# Reuse the validation rules and custom exceptions from Level 1.
from robust_report import (
    PATH,
    OUTDIR,
    COLUMNS,
    BadRecordError,
    parse_row,
    log,
)


# ========== Abstract contracts ==========
class Extractor(ABC):
    def __init__(self, source):
        self.source = source
        self.rows_read = 0

    @abstractmethod
    def extract(self):
        """Return a list of (line_no, row) pairs."""


class Transformer(ABC):
    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, rows):
        """Return the accepted, cleaned records."""


class Loader(ABC):
    def __init__(self, target):
        self.target = Path(target)
        self.rows_written = 0

    @abstractmethod
    def load(self, records):
        """Write records to the target."""


# ========== Concrete classes ==========
class CsvExtractor(Extractor):
    def extract(self):
        with open(self.source, "r", encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            next(reader, None)  # Skip the header.
            rows = [
                (line_no, row)
                for line_no, row in enumerate(reader, start=2)
            ]

        self.rows_read = len(rows)
        return rows


class WeekTransformer(Transformer):
    def __init__(self):
        super().__init__()
        self.seen_ids = set()

    def transform(self, rows):
        records = []

        for line_no, row in rows:
            try:
                record = parse_row(row, self.seen_ids)
            except BadRecordError as error:
                error_type = type(error).__name__
                reason = str(error)
                self.rejected.append((line_no, error_type, reason))
                log.error(
                    "Line %s rejected - %s: %s",
                    line_no,
                    error_type,
                    reason,
                )
            else:
                records.append(record)
                self.seen_ids.add(record["order_id"])

        return records


class CsvLoader(Loader):
    def load(self, records):
        self.target.parent.mkdir(parents=True, exist_ok=True)

        with self.target.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(records)

        self.rows_written = len(records)
        print(
            f"  CsvLoader     {self.rows_written:>2} rows -> "
            f"{self.target.as_posix()}"
        )


class RejectLoader(Loader):
    def load(self, rejected):
        self.target.parent.mkdir(parents=True, exist_ok=True)

        with self.target.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["line_no", "error_type", "reason"])
            writer.writerows(rejected)

        self.rows_written = len(rejected)
        print(
            f"  RejectLoader  {self.rows_written:>2} rows -> "
            f"{self.target.as_posix()}"
        )


# ========== Pipeline (composition) ==========
class Pipeline:
    def __init__(self, extractor, transformer, loaders, reject_loader):
        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):
        rows = self.extractor.extract()
        records = self.transformer.transform(rows)
        for loader in self.loaders:
            loader.load(records)
        self.reject_loader.load(self.transformer.rejected)
        return records


# ========== Level 2 report ==========
def print_report(total_rows, records, rejected):
    totals = defaultdict(float)

    for record in records:
        if record["status"].lower() != "cancelled":
            totals[record["payment"]] += record["amount"]

    grand_total = round(sum(totals.values()), 2)
    cancelled_count = sum(
        record["status"].lower() == "cancelled" for record in records
    )
    failure_rate = (len(rejected) / total_rows * 100) if total_rows else 0

    print("=" * 60)
    print("  Level 2 - same job, built from classes")
    print("=" * 60)
    print(f"  Total rows     : {total_rows}")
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


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    pipeline = Pipeline(
        extractor=CsvExtractor(PATH),
        transformer=WeekTransformer(),
        loaders=[
            CsvLoader(OUTDIR / "orders_week3_clean.csv"),
        ],
        reject_loader=RejectLoader(OUTDIR / "rejected.csv"),
    )

    records = pipeline.run()
    print_report(
        total_rows=pipeline.extractor.rows_read,
        records=records,
        rejected=pipeline.transformer.rejected,
    )


if __name__ == "__main__":
    main()


# ========== Level 3 - retries and JSON loading ==========
import json
import time


class TransientError(Exception):
    """A temporary error that may succeed when retried."""


class FlakyCsvExtractor(CsvExtractor):
    """Simulate a network drive that fails on the first two attempts."""

    def __init__(self, source):
        super().__init__(source)
        self.attempts = 0

    def extract(self):
        self.attempts += 1

        if self.attempts <= 2:
            raise TransientError("network drive not available")

        return super().extract()


class RetryingExtractor(Extractor):
    """Wrap another extractor and retry temporary failures."""

    def __init__(self, inner, max_tries=4):
        super().__init__(inner.source)
        self.inner = inner
        self.max_tries = max_tries
        self.attempts = 0

    def extract(self):
        delay = 0.1

        for attempt in range(1, self.max_tries + 1):
            self.attempts = attempt
            try:
                rows = self.inner.extract()
            except TransientError as error:
                if attempt == self.max_tries:
                    log.error(
                        "Extraction failed after %s attempts: %s",
                        self.max_tries,
                        error,
                    )
                    raise

                log.warning(
                    "Attempt %s failed (%s) - retrying in %.1f s",
                    attempt,
                    error,
                    delay,
                )
                time.sleep(delay)
                delay *= 2
            else:
                self.rows_read = self.inner.rows_read
                return rows


class JsonLoader(Loader):
    """Write cleaned records to a JSON file."""

    def load(self, records):
        self.target.parent.mkdir(parents=True, exist_ok=True)

        with self.target.open("w", encoding="utf-8") as fh:
            json.dump(records, fh, ensure_ascii=False, indent=2)

        self.rows_written = len(records)
        print(
            f"  JsonLoader    {self.rows_written:>2} rows -> "
            f"{self.target.as_posix()}"
        )


def level_3():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    flaky_extractor = FlakyCsvExtractor(PATH)
    retrying_extractor = RetryingExtractor(flaky_extractor)

    pipeline = Pipeline(
        extractor=retrying_extractor,
        transformer=WeekTransformer(),
        loaders=[
            CsvLoader(OUTDIR / "orders_week3_clean.csv"),
            JsonLoader(OUTDIR / "orders_week3_clean.json"),
        ],
        reject_loader=RejectLoader(OUTDIR / "rejected_level3.csv"),
    )

    records = pipeline.run()

    print(
        f"  Level 3: {retrying_extractor.rows_read} rows read after "
        f"{retrying_extractor.attempts} attempts, {len(records)} good rows"
    )


if __name__ == "__main__":
    print()
    level_3()

