# Implementation blueprint (tool-agnostic)

This document describes **what any planning platform must provide** to run SBI,
independent of vendor. Platform guides (`platforms/<tool>/`) map each element
below to concrete objects of that tool. Maths: see [methodology.md](methodology.md).

## 1. Platform capabilities required

| # | Capability | Why |
|---|---|---|
| C1 | Access to a **lagged forecast** per leaf item and past bucket (forecast snapshot / version history / "lag N" key figure) | SBI compares what was planned *lag* buckets earlier with what happened |
| C2 | Access to **actuals** per leaf item and past bucket | the other side of the deviation |
| C3 | **Calculated measures at leaf level** that aggregate up the hierarchy by **SUM** | additive components |
| C4 | **Node-level formula** measures that are recalculated per hierarchy node (not summed) | SBI, Bias, DPA, SBIwpc are ratios |
| C5 | **Time-window sum** (sum of a measure over the last *W* buckets ending in bucket *b*) | rolling calculation window |
| C6 | Square root and a lookup table / function (no Student‑t needed – table supplied) | SBI formula |
| C7 | **Alerts / exceptions** driven by a measure and thresholds, shown on hierarchy nodes and in a work list | planner follow-up |
| C8 | Conditional **colouring** of measure cells | band visualisation |

If C1 is missing, the platform must first be configured to keep forecast
snapshots – SBI cannot be calculated retroactively without them.

## 2. Parameters

| Parameter | Typical value | Note |
|---|---|---|
| Lag(s) | 1 month / 4 weeks / 3 months | one SBI profile per lag |
| Window `W` (buckets) | weekly: 14 · monthly: 12 | ≥ 9 (methodology §5) |
| Evidence threshold | 1.0 | \|SBI\| > 1 |
| Tendency threshold | 0.75 | |
| Zero policy | skip both-zero buckets | |
| Actuals definition | orders / sales / shipments | business decision, document it |

## 3. Measure architecture

Four layers. Names are suggestions; keep them identical across platforms to
ease reconciliation.

### Layer 1 – per-bucket components (leaf, SUM up)

Calculated for each leaf item *i* and past bucket *b*, aggregated by **SUM**:

| Measure | Leaf formula | Notes |
|---|---|---|
| `SBI_OBS` | 1 if observation (methodology §1) else 0 | |
| `SBI_D` | `F − A` if observation else 0 | |
| `SBI_ABSD` | `\|F − A\|` if observation else 0 | **must** be computed at leaf level, then summed |
| `SBI_FCST` | `F` if observation else 0 | |
| `SBI_ACT` | `A` if observation else 0 | |

### Layer 2 – window components (any node)

For node *k* and bucket *b*: `SBI_N_W = Σ SBI_OBS(k, b−W+1 … b)`, and the same
for `D_W`, `ABSD_W`, `FCST_W`, `ACT_W`.

Because sums commute, the window can be applied **after** aggregation: take the
node's aggregated Layer‑1 values and sum them over the window. This is usually
much cheaper than windowing every leaf.

### Layer 3 – ratio measures (any node, never summed)

| Measure | Formula |
|---|---|
| `SBI` | `D_W · √(2·N_W/π) / (ABSD_W · t(max(1, N_W−1)))`; empty if `N_W = 0` or `ABSD_W = 0` |
| `SBI_LB`, `SBI_UB` | `D_W/N_W ∓ t · (ABSD_W/N_W) · √(π/2) / √N_W` |
| `SBI_BIAS` | `D_W / FCST_W` |
| `SBI_DPA` | `1 − ABSD_W / FCST_W` |
| `SBI_BAND` | classification (methodology §3) |

### Layer 4 – leaf-weighted indicator

| Measure | Level | Formula | Aggregation |
|---|---|---|---|
| `SBI_W` | leaf | `FCST_W(i,b)` if `\|SBI(i,b)\| > evidence` else 0 | SUM |
| `SBI_WPC` | any node | `SBI_W / FCST_W` | ratio |

`SBI_W` must use each **leaf's own** SBI – it cannot be derived from the node.
Yearly / YTD `SBI_WPC` = arithmetic mean of the per-bucket values.

## 4. Alerts

| Alert | Condition | Severity |
|---|---|---|
| SBI over – evidence | `SBI > evidence` | high |
| SBI under – evidence | `SBI < −evidence` | high |
| SBI over – tendency | `tendency < SBI ≤ evidence` | medium |
| SBI under – tendency | `−evidence ≤ SBI < −tendency` | medium |
| SBI no data | `N_W = 0` | info (the "exceptions" list) |

Evaluate alerts on the **last closed past bucket** by default. Where the
platform supports it, combine the four bias alerts so only the most severe one
shows per item.

## 5. Planner views

1. **Hierarchy view** – nodes with SBI, Bias, DPA, N, sorted by SBI descending
   (over-forecast first, under-forecast last).
2. **Item ranking** – leaf items only, sorted by SBI.
3. **Exceptions** – items with no observations in the window.
4. **Trend** – lagged forecast vs actuals and deviation per bucket for the
   selected node.
5. **SBIwpc** – per category/market, per bucket, plus period average; drill down
   sorted by `SBI_W`.

## 6. Colour bands

| Band | Suggested colour |
|---|---|
| \|SBI\| ≤ 0.75 | none / green |
| 0.75 < \|SBI\| ≤ 1 | amber |
| \|SBI\| > 1 | red |
| no data | grey |

## 7. Validation

1. Load `core/tests/data/synthetic_obs.csv` into a test environment (9 items,
   3 categories, 2 businesses, 24 buckets; columns map to C1/C2).
2. Set `W = 12`, evidence 1.0, tendency 0.75, skip both-zero.
3. Export Layer 2–4 measures for bucket 24 per node and compare with
   `core/tests/data/expected_nodes.csv`; export `SBI_WPC` per bucket and
   compare with `expected_wpc.csv`.
4. Tolerances: components 1e‑6, ratios 1e‑4.

## 8. Platform mapping

| Blueprint element | OMP (Unison Planner, FCT/PLS) | Other platforms |
|---|---|---|
| Leaf item | ForecastItem | to be contributed |
| Hierarchy node | PyramidNode | |
| C1 lagged forecast | Version History Line `SBI/LagForecast` (Line, Forecast group, Number of cycles) | |
| C2 actuals | `GetSalesHistory` (or a sales line) | |
| Layers 1–3 | computed inside the Expression `SBI_Core` (pooled over the given items) | |
| Measure shown to planners | optional user-defined line `SBI/Value` (`ValueFormula` / `AggrValueFormula`) | |
| Alerts | ConflictDef UserDefined on ForecastItem (evidence, tendency) + PlanningViewCell | |
| Work list | To-do List (ranking `abs(ViolationValue)`, extra line) | |
| Colour bands | ColorSubScheme on the PlanningViewCell conflict | |

See [`platforms/omp/`](../../platforms/omp/README.md) for the OMP build guide.
