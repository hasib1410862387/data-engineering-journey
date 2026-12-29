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

**Actual result:**

- Actual rows after duplicate: 1653
- Actual revenue increase: 349520.75
- Actual total revenue: 1053119.50

**Conclusion:** My prediction was correct. Duplicating the Dhaka city
entry created 547 additional rows and duplicated the corresponding revenue.






## Experiment 2: Remove the "No manager" fill

**Prediction:**

If I remove the line that fills missing manager values with `"No manager"`, Pandas will keep those manager values as NaN.

- Expected total rows: 1,106
- Expected missing manager orders: 102
- Expected missing manager revenue: ৳72,587.75
- Expected revenue shown in the manager table: ৳631,011.00

**Reason:** Pandas `groupby()` excludes NaN groups by default, so the revenue belonging to orders without a manager will not appear in the manager revenue table.

**Actual result:**

- Actual total rows: 1106
- Actual missing manager rows: 102
- Actual manager table revenue: 631011.00
- Missing manager revenue: 72587.75

**Conclusion:** My prediction was correct. Without filling missing manager values with "No manager", Pandas groupby excluded those 102 orders from the manager revenue table. This caused ৳72,587.75 in revenue to be missing from the grouped result.





## Experiment 3: Use UTC instead of Dhaka time

**Prediction:**

If I calculate monthly revenue using UTC timestamps instead of Dhaka timestamps:

- Expected total revenue: ৳703,598.75
- Expected monthly revenue distribution: Different.
- Expected number of orders: 1,106.

**Reason:** Dhaka is UTC+6. Some orders near the end of a month in UTC may move into the next month after conversion to Dhaka time. The overall revenue should remain unchanged, but monthly revenue may shift.

**Actual result:**

- UTC total revenue: ৳703598.75
- Dhaka total revenue: ৳703598.75
- Total orders: 1106
- Orders moving into a different month: 6

Example:

- Order ID: ORD302814
- UTC: 2026-12-31 23:04:00
- Dhaka: 2027-01-01 05:04:00

**Conclusion:** My prediction was correct. The total revenue remained unchanged, but monthly revenue distribution changed because Dhaka time is UTC+6. Six orders moved into the next calendar month after timezone conversion.
