"""Generate a deterministic synthetic dataset for tests and OMP reconciliation.

Hierarchy: Business > Category > Item. 24 past buckets per item.
Each item has a known bias profile so the expected band is predictable.

Usage:  python tools/make_synthetic.py [out.csv]
"""
import csv
import random
import sys

PROFILES = [
    # item,     category, business, base, bias (fcst multiplier), noise, zero_share
    ("ITEM_OVER_1",  "CAT_A", "BUS_1", 500, 1.25, 0.15, 0.0),
    ("ITEM_OVER_2",  "CAT_A", "BUS_1", 120, 1.15, 0.20, 0.0),
    ("ITEM_FLAT_1",  "CAT_A", "BUS_1", 800, 1.00, 0.20, 0.0),
    ("ITEM_UNDER_1", "CAT_B", "BUS_1", 300, 0.80, 0.15, 0.0),
    ("ITEM_FLAT_2",  "CAT_B", "BUS_1",  60, 1.00, 0.40, 0.0),
    ("ITEM_SPARSE",  "CAT_B", "BUS_1",  10, 1.30, 0.50, 0.6),
    ("ITEM_UNDER_2", "CAT_C", "BUS_2", 950, 0.92, 0.08, 0.0),
    ("ITEM_FLAT_3",  "CAT_C", "BUS_2", 400, 1.00, 0.10, 0.0),
    ("ITEM_NODATA",  "CAT_C", "BUS_2",   0, 1.00, 0.00, 1.0),
]
BUCKETS = 24


def generate(seed: int = 42):
    rnd = random.Random(seed)
    rows = []
    for item, cat, bus, base, bias, noise, zero_share in PROFILES:
        for b in range(1, BUCKETS + 1):
            if rnd.random() < zero_share:
                act, fcst = 0, 0
            else:
                act = max(0, round(base * (1 + rnd.gauss(0, noise))))
                fcst = max(0, round(base * bias * (1 + rnd.gauss(0, noise / 2))))
            rows.append({"item": item, "category": cat, "business": bus,
                         "bucket": b, "forecast": fcst, "actual": act})
    return rows


def main(path: str = "tests/data/synthetic_obs.csv"):
    rows = generate()
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {path}")


if __name__ == "__main__":
    main(*sys.argv[1:])
