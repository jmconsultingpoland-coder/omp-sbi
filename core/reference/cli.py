"""Compute golden SBI outputs from an observation CSV.

Input columns: item, category, business, bucket, forecast, actual
Outputs (to --out directory):
  expected_nodes.csv  - components + SBI per node (item / category / business / TOTAL)
                        for the window ending at --end
  expected_wpc.csv    - rolling SBIwpc per category, business and TOTAL per end bucket,
                        plus period average row (bucket = "AVG")

Usage:
  python -m reference.cli tests/data/synthetic_obs.csv --window 12 --out tests/data   (run from core/)
"""
import argparse
import csv
import os
from collections import defaultdict

from .sbi import Components, classify, period_average, sbiwpc, window_components


def _fmt(x, nd=6):
    return "" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def load(path):
    series = defaultdict(dict)
    meta = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            it = r["item"]
            series[it][int(r["bucket"])] = (float(r["forecast"]), float(r["actual"]))
            meta[it] = (r["category"], r["business"])
    return series, meta


def nodes_of(meta):
    groups = defaultdict(list)
    for it, (cat, bus) in meta.items():
        groups[("ITEM", it)].append(it)
        groups[("CATEGORY", cat)].append(it)
        groups[("BUSINESS", bus)].append(it)
        groups[("TOTAL", "TOTAL")].append(it)
    return groups


def run(path, window, end, out, zero_policy="skip_both_zero", evidence=1.0, tendency=0.75):
    series, meta = load(path)
    last = max(max(s) for s in series.values())
    end = end or last
    groups = nodes_of(meta)
    os.makedirs(out, exist_ok=True)

    order = {"TOTAL": 0, "BUSINESS": 1, "CATEGORY": 2, "ITEM": 3}
    with open(os.path.join(out, "expected_nodes.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["level", "node", "n", "sum_d", "sum_abs_d", "sum_fcst", "sum_act",
                    "mean_d", "lbound", "ubound", "sbi", "band", "bias", "dpa", "sbiwpc"])
        for (lvl, node) in sorted(groups, key=lambda k: (order[k[0]], k[1])):
            leaves = [window_components(series[i], end, window, zero_policy) for i in sorted(groups[(lvl, node)])]
            c = Components.total(leaves)
            w.writerow([lvl, node, c.n, _fmt(c.sum_d), _fmt(c.sum_abs_d), _fmt(c.sum_fcst),
                        _fmt(c.sum_act), _fmt(c.mean_d), _fmt(c.lbound), _fmt(c.ubound),
                        _fmt(c.sbi), classify(c.sbi, evidence, tendency), _fmt(c.bias),
                        _fmt(c.dpa), _fmt(sbiwpc(leaves, evidence))])

    with open(os.path.join(out, "expected_wpc.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["level", "node", "end_bucket", "sbiwpc"])
        for (lvl, node) in sorted(groups, key=lambda k: (order[k[0]], k[1])):
            if lvl == "ITEM":
                continue
            vals = []
            for e in range(window, last + 1):
                v = sbiwpc([window_components(series[i], e, window, zero_policy)
                            for i in groups[(lvl, node)]], evidence)
                vals.append(v)
                w.writerow([lvl, node, e, _fmt(v)])
            w.writerow([lvl, node, "AVG", _fmt(period_average(vals))])
    print(f"golden files written to {out} (window={window}, end={end})")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--window", type=int, default=12)
    p.add_argument("--end", type=int, default=None)
    p.add_argument("--out", default="tests/data")
    p.add_argument("--zero-policy", default="skip_both_zero")
    a = p.parse_args()
    run(a.csv, a.window, a.end, a.out, a.zero_policy)


if __name__ == "__main__":
    main()
