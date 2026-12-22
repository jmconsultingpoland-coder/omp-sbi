# Methodology

The **Systematic Bias Indicator (SBI)** answers one question for any node of a
product / customer hierarchy:

> Is the forecast error here *consistently* in one direction, or is it noise?

Classic **DP bias** (`Σ(F − A) / ΣF`) tells you *how big* the average error is,
but not whether it is statistically meaningful. A +20 % bias on 3 buckets of a
volatile item can be pure chance; a −4 % bias across 3 000 item-buckets almost
certainly is not. SBI makes that distinction with a single number that has the
same meaning at every level of the hierarchy.

## 1. Observations

An **observation** is one *leaf planning item* (the most detailed level at which the
forecast is planned, e.g. product × customer × location) in one
*past bucket* inside the calculation window.

| Symbol | Meaning |
|---|---|
| `F` | Lagged forecast for the bucket – the forecast that was valid *lag* buckets before it (e.g. Lag 1 month, W‑4). |
| `A` | Actuals for the bucket (orders, sales, shipments – defined by the business). |
| `D = F − A` | Forecast deviation. **D > 0 = over-forecast**, D < 0 = under-forecast. |

A bucket where both `F` and `A` are zero is **not** an observation (default
`zero_policy: skip_both_zero`): nothing was planned and nothing happened.
A bucket with a forecast but no actuals (or the other way round) **is** an
observation – that is exactly the error we want to see.

Exception – `zero_policy: skip_zero_forecast`: when the lagged forecast comes
from stored forecast versions, a value of 0 can also mean "no version was
stored for that cycle" (history shorter than the window, items created
recently). The tool cannot tell the two apart, so buckets with a lagged
forecast of 0 are skipped. The price: a genuine forecast of 0 against real
sales is not counted. Use this policy whenever the version history may be
shorter than the window.

## 2. From confidence interval to SBI

For the `n` observations of a node we estimate the mean deviation and its 95 %
confidence interval:

```
mean(D) ± t(0.975, n−1) · s / √n
```

The spread `s` is not the textbook standard deviation. It is estimated
robustly from the *mean absolute deviation*:

```
s = MAD · √(π/2),   MAD = Σ|D| / n
```

(For a normal variable `E|X| / √E[X²] = √(2/π)`; MAD is less sensitive to a
single outlier bucket than the standard deviation.) Note that MAD is taken
around zero, not around the mean – it measures the size of the errors.

SBI expresses *how far the interval is from zero* by dividing the mean by the
interval half-width:

```
SBI = mean(D) / ( t · s / √n )
```

Substituting gives the closed form used everywhere in this repository:

```
          Σ D · √(2n / π)
SBI = ─────────────────────────
       Σ|D| · t(0.975, max(1, n−1))
```

`|SBI| > 1` ⇔ the confidence interval does not contain zero.

## 3. Interpretation

| SBI | Band | Meaning |
|---|---|---|
| `SBI > 1` | **OVER_EVIDENCE** | Statistically significant over-forecasting |
| `0.75 < SBI ≤ 1` | OVER_TENDENCY | Tendency to over-forecast – watch |
| `−0.75 ≤ SBI ≤ 0.75` | NONE | No evidence of systematic bias |
| `−1 ≤ SBI < −0.75` | UNDER_TENDENCY | Tendency to under-forecast – watch |
| `SBI < −1` | **UNDER_EVIDENCE** | Statistically significant under-forecasting |
| undefined | NO_DATA | `n = 0`, or `Σ\|D\| = 0` (perfect forecast) |

The *acceptance region* is `|SBI| ≤ 1`. Both thresholds are parameters
(`calc.thresholds`).

## 4. Aggregation through the hierarchy

SBI is **not additive** – never sum or average it. Every node is calculated
from five additive components:

| Component | Aggregation |
|---|---|
| `n` | Σ of leaf observation counts |
| `ΣD` | Σ |
| `Σ\|D\|` | Σ of **per-observation** absolute deviations – never `\|ΣD\|` of a leaf |
| `ΣF`, `ΣA` | Σ (for Bias, DPA and weighting) |

Consequences:

* A parent can be flagged when none of its children is: pooling observations
  shrinks the interval (see `CAT_B` in the synthetic golden data).
* Opposite biases in children cancel in the parent's ΣD – the parent can look
  unbiased although every child is biased. SBIwpc (below) exposes this.

## 5. Minimum number of observations

When all deviations have the same sign, `ΣD = Σ|D|` and SBI reaches its
maximum:

```
\|SBI\| ≤ √(2n/π) / t(0.975, n−1)
```

| n | 5 | 6 | 7 | 8 | **9** | 12 | 14 |
|---|---|---|---|---|---|---|---|
| max \|SBI\| | 0.64 | 0.76 | 0.86 | 0.95 | **1.04** | 1.26 | 1.38 |

A single leaf item needs **at least 9 observations** in the window before it
can ever be classified as *evidence*, and 6 before it can show a *tendency*.
With weekly buckets a 14-bucket window is comfortable; with **monthly buckets
the window should be at least 9, typically 12**. Implementations should
warn when the configured window is shorter than 9 buckets.

## 6. Calculation window

SBI for bucket `b` uses the observations in buckets `b − W + 1 … b`
(rolling window of `W` buckets, parameter `calc.window_buckets`). Evaluated for
every past bucket this yields an SBI time series per node.

## 7. Weighted SBI Percentage (SBIwpc)

SBIwpc measures *how much of the volume* sits in significantly biased items:

```
               Σ  F_window(i)   over leaves i of the node with |SBI_i| > 1
SBIwpc(node) = ────────────────────────────────────────────────────────────
               Σ  F_window(i)   over all leaves i of the node
```

* `F_window(i)` = sum of the lagged forecast of leaf `i` over the window.
* The flag uses each **leaf's own** SBI, not the node's SBI.
* 0 % = no volume in biased items; 100 % = all volume biased.

## 8. Period figures

Yearly and year-to-date figures of SBIwpc are the **arithmetic mean** of the
per-bucket values in the period (buckets without a value are ignored).

## 9. Supporting measures

| Measure | Formula |
|---|---|
| Mean deviation | `ΣD / n` |
| CI lower / upper bound | `mean ∓ t · (Σ\|D\|/n) · √(π/2) / √n` |
| DP Bias | `ΣD / ΣF` |
| DPA | `1 − Σ\|D\| / ΣF` |

## 10. Reference implementation

`reference/sbi.py` implements every formula above with the Python standard
library only. It is the specification: every platform implementation must
reproduce its outputs on `tests/data/synthetic_obs.csv`
(see `implementation-blueprint.md` §7).

The t quantile uses an exact table for df 1–30 and a Cornish–Fisher expansion
above (error < 1e‑7). Platform implementations should use the same table and
expansion (most planning tools have no Student‑t function) so that both sides
agree to the last digit.
