"""
Systematic Bias Indicator (SBI) - reference implementation.

Pure Python, standard library only. This module is the *specification* that
every platform implementation (OMP, ...) must reproduce. Each deployment is
reconciled against the numbers produced here (see core/docs/implementation-blueprint.md).

Conventions
-----------
* One observation = one leaf planning item (most detailed planning level) x one past bucket.
* D = lagged forecast - actuals.  D > 0 means over-forecasting.
* All aggregation is done on the additive components (n, sum D, sum |D|, ...);
  SBI itself is never summed or averaged across items.

SBI = mean(D) / half-width of the 95% confidence interval of mean(D),
with the standard deviation estimated as  MAD * sqrt(pi/2)  where
MAD = sum|D| / n.  This simplifies to

    SBI = sum(D) * sqrt(2n/pi) / ( sum|D| * t(0.975, max(1, n-1)) )
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

__all__ = [
    "T975", "t_quantile_975", "Components", "is_observation", "components",
    "sbi", "max_attainable_sbi", "classify", "window_components",
    "sbiwpc", "period_average", "BAND_ORDER",
]

# --------------------------------------------------------------------------
# Student t, two-sided 95% (0.975 quantile). Exact table for df 1..30,
# Cornish-Fisher expansion above (abs error < 1e-7 for df >= 30).
# Platform implementations must use the same table/expansion.
# --------------------------------------------------------------------------
T975: Tuple[float, ...] = (
    12.706205, 4.302653, 3.182446, 2.776445, 2.570582,
    2.446912, 2.364624, 2.306004, 2.262157, 2.228139,
    2.200985, 2.178813, 2.160369, 2.144787, 2.131450,
    2.119905, 2.109816, 2.100922, 2.093024, 2.085963,
    2.079614, 2.073873, 2.068658, 2.063899, 2.059539,
    2.055529, 2.051831, 2.048407, 2.045230, 2.042272,
)
_Z975 = 1.959963984540054


def t_quantile_975(df: int) -> float:
    """0.975 quantile of Student's t with `df` degrees of freedom (df >= 1)."""
    if df < 1:
        raise ValueError("df must be >= 1")
    if df <= len(T975):
        return T975[df - 1]
    z = _Z975
    return (z
            + (z**3 + z) / (4 * df)
            + (5*z**5 + 16*z**3 + 3*z) / (96 * df**2)
            + (3*z**7 + 19*z**5 + 17*z**3 - 15*z) / (384 * df**3)
            + (79*z**9 + 776*z**7 + 1482*z**5 - 1920*z**3 - 945*z) / (92160 * df**4))


# --------------------------------------------------------------------------
# Additive components
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Components:
    """Additive building blocks. Summable across items and buckets."""
    n: int = 0              # number of observations
    sum_d: float = 0.0      # sum of (forecast - actual)
    sum_abs_d: float = 0.0  # sum of |forecast - actual|  (taken per observation!)
    sum_fcst: float = 0.0   # sum of lagged forecast
    sum_act: float = 0.0    # sum of actuals

    def __add__(self, other: "Components") -> "Components":
        return Components(self.n + other.n, self.sum_d + other.sum_d,
                          self.sum_abs_d + other.sum_abs_d,
                          self.sum_fcst + other.sum_fcst, self.sum_act + other.sum_act)

    @staticmethod
    def total(parts: Iterable["Components"]) -> "Components":
        out = Components()
        for p in parts:
            out = out + p
        return out

    # ---- derived measures ------------------------------------------------
    @property
    def mean_d(self) -> Optional[float]:
        return self.sum_d / self.n if self.n else None

    @property
    def sbi(self) -> Optional[float]:
        return sbi(self)

    @property
    def half_width(self) -> Optional[float]:
        """Half-width of the 95% CI of mean(D)."""
        if not self.n:
            return None
        s = (self.sum_abs_d / self.n) * math.sqrt(math.pi / 2)
        return t_quantile_975(max(1, self.n - 1)) * s / math.sqrt(self.n)

    @property
    def lbound(self) -> Optional[float]:
        return None if self.n == 0 else self.mean_d - self.half_width

    @property
    def ubound(self) -> Optional[float]:
        return None if self.n == 0 else self.mean_d + self.half_width

    @property
    def bias(self) -> Optional[float]:
        """Classic DP bias: sum D / sum forecast."""
        return self.sum_d / self.sum_fcst if self.sum_fcst else None

    @property
    def dpa(self) -> Optional[float]:
        """Demand plan accuracy: 1 - sum|D| / sum forecast."""
        return 1 - self.sum_abs_d / self.sum_fcst if self.sum_fcst else None


def is_observation(fcst: Optional[float], act: Optional[float],
                   zero_policy: str = "skip_both_zero") -> bool:
    """Does this (item, bucket) pair count as an observation?

    zero_policy:
      * "skip_both_zero"  - forecast == 0 and actual == 0 is not an observation (default)
      * "skip_zero_forecast" - forecast == 0 is not an observation (use when the
                              lagged forecast cannot distinguish "0" from "no
                              version stored", e.g. OMP Version History lines)
      * "keep_all"        - every bucket with both values present counts
    Missing values (None) never count.
    """
    if fcst is None or act is None:
        return False
    if zero_policy == "skip_both_zero":
        return not (fcst == 0 and act == 0)
    if zero_policy == "skip_zero_forecast":
        return fcst != 0
    if zero_policy == "keep_all":
        return True
    raise ValueError(f"unknown zero_policy {zero_policy!r}")


def components(pairs: Iterable[Tuple[Optional[float], Optional[float]]],
               zero_policy: str = "skip_both_zero") -> Components:
    """Components of a set of (forecast, actual) pairs."""
    n = 0
    sd = sad = sf = sa = 0.0
    for f, a in pairs:
        if not is_observation(f, a, zero_policy):
            continue
        d = f - a
        n += 1
        sd += d
        sad += abs(d)
        sf += f
        sa += a
    return Components(n, sd, sad, sf, sa)


def sbi(c: Components) -> Optional[float]:
    """SBI of a component set; None when undefined (no observations or no error)."""
    if c.n == 0 or c.sum_abs_d == 0:
        return None
    return c.sum_d * math.sqrt(2 * c.n / math.pi) / (c.sum_abs_d * t_quantile_975(max(1, c.n - 1)))


def max_attainable_sbi(n: int) -> float:
    """Upper bound of |SBI| for n observations (reached when all D have the same sign)."""
    if n < 1:
        return 0.0
    return math.sqrt(2 * n / math.pi) / t_quantile_975(max(1, n - 1))


# --------------------------------------------------------------------------
# Classification
# --------------------------------------------------------------------------
BAND_ORDER = ("OVER_EVIDENCE", "OVER_TENDENCY", "NONE", "UNDER_TENDENCY", "UNDER_EVIDENCE", "NO_DATA")


def classify(value: Optional[float], evidence: float = 1.0, tendency: float = 0.75) -> str:
    """Map an SBI to a band. Acceptance region is |SBI| <= evidence."""
    if value is None:
        return "NO_DATA"
    if value > evidence:
        return "OVER_EVIDENCE"
    if value < -evidence:
        return "UNDER_EVIDENCE"
    if value > tendency:
        return "OVER_TENDENCY"
    if value < -tendency:
        return "UNDER_TENDENCY"
    return "NONE"


# --------------------------------------------------------------------------
# Time window and weighted indicator
# --------------------------------------------------------------------------
Series = Mapping[int, Tuple[Optional[float], Optional[float]]]  # bucket index -> (fcst, act)


def window_components(series: Series, end_bucket: int, window: int,
                      zero_policy: str = "skip_both_zero") -> Components:
    """Components over buckets end_bucket-window+1 .. end_bucket (inclusive)."""
    if window < 1:
        raise ValueError("window must be >= 1")
    rng = range(end_bucket - window + 1, end_bucket + 1)
    return components((series.get(b, (None, None)) for b in rng), zero_policy)


def sbiwpc(leaves: Iterable[Components], evidence: float = 1.0) -> Optional[float]:
    """Weighted SBI percentage of a group of leaf items.

    = sum of window forecast of leaves with |SBI| > evidence
      / sum of window forecast of all leaves.
    Weight = each leaf's own SBI; the group's SBI is NOT used.
    """
    num = den = 0.0
    for c in leaves:
        den += c.sum_fcst
        s = sbi(c)
        if s is not None and abs(s) > evidence:
            num += c.sum_fcst
    return num / den if den else None


def period_average(values: Iterable[Optional[float]]) -> Optional[float]:
    """Yearly / YTD figure: arithmetic mean of per-bucket values (None ignored)."""
    v = [x for x in values if x is not None]
    return sum(v) / len(v) if v else None
