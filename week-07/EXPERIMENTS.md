# Assignment 7 — Experiments

## Experiment 1: Duplicate a city row

**Prediction:**

If I duplicate the Dhaka row in `cities.csv`, the left merge will match each Dhaka order twice.

- Expected original rows: 1,106
- Expected Dhaka orders: 547
- Expected rows after duplicate: 1,653
- Expected revenue increase: ৳349,520.75
- Expected total revenue after duplicate: ৳1,053,119.50

**Reason:** A duplicate city entry creates multiple matches during a merge, duplicating the matching order rows and their revenue.

## Experiment 2: Remove the "No manager" fill

**Prediction:**

If I remove the line that fills missing manager values with `"No manager"`, Pandas will keep those manager values as NaN.

- Expected total rows: 1,106
- Expected missing manager orders: 102
- Expected missing manager revenue: ৳72,587.75
- Expected revenue shown in the manager table: ৳631,011.00

**Reason:** Pandas `groupby()` excludes NaN groups by default, so the revenue belonging to orders without a manager will not appear in the manager revenue table.

## Experiment 3: Use UTC instead of Dhaka time

**Prediction:**

If I calculate monthly revenue using UTC timestamps instead of Dhaka timestamps:

- Expected total revenue: ৳703,598.75
- Expected monthly revenue distribution: Different.
- Expected number of orders: 1,106.

**Reason:** Dhaka is UTC+6. Some orders near the end of a month in UTC may move into the next month after conversion to Dhaka time. The overall revenue should remain unchanged, but monthly revenue may shift.