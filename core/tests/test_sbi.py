import csv
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reference.sbi import (Components, classify, components, max_attainable_sbi,  # noqa: E402
                           period_average, sbi, sbiwpc, t_quantile_975, window_components)
from reference import cli  # noqa: E402
from tools import make_synthetic  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "data")

# scipy.stats.t.ppf(0.975, df) reference values (computed offline)
SCIPY_T = {31: 2.039513, 40: 2.021075, 60: 2.000298, 100: 1.983972, 120: 1.979930, 500: 1.964720}


def excel_elsbi(diff, absdiff, count):
    """Literal port of the original spreadsheet calculated field:
    Diff*SQRT(Count*2/PI())/(AbsDiff*TINV(0.05,MAX(1,Count-1)))"""
    return diff * math.sqrt(count * 2 / math.pi) / (absdiff * t_quantile_975(max(1, count - 1)))


class TQuantile(unittest.TestCase):
    def test_table(self):
        self.assertAlmostEqual(t_quantile_975(1), 12.706205, places=6)
        self.assertAlmostEqual(t_quantile_975(13), 2.160369, places=6)
        self.assertAlmostEqual(t_quantile_975(30), 2.042272, places=6)

    def test_expansion_matches_scipy(self):
        for df, v in SCIPY_T.items():
            self.assertAlmostEqual(t_quantile_975(df), v, places=5, msg=f"df={df}")

    def test_continuous_at_table_edge(self):
        self.assertLess(abs(t_quantile_975(31) - t_quantile_975(30)), 0.005)

    def test_df_zero_rejected(self):
        with self.assertRaises(ValueError):
            t_quantile_975(0)


class Formula(unittest.TestCase):
    D = [120, -40, 210, 95, -10, 180, 60, 140, -75, 220, 30, 110, 90, -20]

    def comps(self):
        # forecast = actual + D, actual 1000
        return components((1000 + d, 1000) for d in self.D)

    def test_closed_form_equals_ci_definition(self):
        c = self.comps()
        self.assertAlmostEqual(c.sbi, c.mean_d / c.half_width, places=12)

    def test_matches_spreadsheet_field(self):
        c = self.comps()
        self.assertAlmostEqual(c.sbi, excel_elsbi(c.sum_d, c.sum_abs_d, c.n), places=12)

    def test_ci_excludes_zero_iff_abs_sbi_gt_1(self):
        c = self.comps()
        self.assertEqual(c.lbound > 0 or c.ubound < 0, abs(c.sbi) > 1)

    def test_sign(self):
        self.assertGreater(components([(110, 100)] * 10).sbi, 0)   # over-forecast
        self.assertLess(components([(90, 100)] * 10).sbi, 0)       # under-forecast

    def test_scale_invariant(self):
        a = components((1000 + d, 1000) for d in self.D).sbi
        b = components((10 * (1000 + d), 10000) for d in self.D).sbi
        self.assertAlmostEqual(a, b, places=12)

    def test_bias_and_dpa(self):
        c = components([(110, 100), (90, 100)])
        self.assertAlmostEqual(c.bias, 0.0)
        self.assertAlmostEqual(c.dpa, 1 - 20 / 200)


class EdgeCases(unittest.TestCase):
    def test_no_observations(self):
        self.assertIsNone(sbi(Components()))
        self.assertEqual(classify(None), "NO_DATA")

    def test_perfect_forecast_is_undefined(self):
        self.assertIsNone(components([(100, 100)] * 12).sbi)

    def test_single_observation_uses_df_1(self):
        c = components([(150, 100)])
        self.assertAlmostEqual(c.sbi, math.sqrt(2 / math.pi) / 12.706205, places=6)

    def test_zero_policy(self):
        pairs = [(0, 0), (0, 0), (10, 5)]
        self.assertEqual(components(pairs).n, 1)
        self.assertEqual(components(pairs, "keep_all").n, 3)
        self.assertEqual(components([(0, 5), (0, 0), (10, 5)], "skip_zero_forecast").n, 1)
        self.assertEqual(components([(None, 5), (5, None)]).n, 0)
        with self.assertRaises(ValueError):
            components(pairs, "bogus")

    def test_one_sided_forecast_counts(self):
        # forecast but no sales (and vice versa) are real observations
        self.assertEqual(components([(10, 0), (0, 10)]).n, 2)


class MinimumObservations(unittest.TestCase):
    def test_bound_is_attained(self):
        for n in (3, 9, 14):
            self.assertAlmostEqual(components([(110, 100)] * n).sbi, max_attainable_sbi(n), places=12)

    def test_evidence_needs_9_observations(self):
        self.assertLess(max_attainable_sbi(8), 1.0)
        self.assertGreater(max_attainable_sbi(9), 1.0)

    def test_tendency_needs_6_observations(self):
        self.assertLess(max_attainable_sbi(5), 0.75)
        self.assertGreater(max_attainable_sbi(6), 0.75)


class Classification(unittest.TestCase):
    def test_bands(self):
        self.assertEqual(classify(1.2), "OVER_EVIDENCE")
        self.assertEqual(classify(1.0), "OVER_TENDENCY")     # acceptance region is |SBI| <= 1
        self.assertEqual(classify(0.8), "OVER_TENDENCY")
        self.assertEqual(classify(0.75), "NONE")
        self.assertEqual(classify(0.0), "NONE")
        self.assertEqual(classify(-0.8), "UNDER_TENDENCY")
        self.assertEqual(classify(-1.01), "UNDER_EVIDENCE")

    def test_custom_thresholds(self):
        self.assertEqual(classify(1.2, evidence=1.5, tendency=1.0), "OVER_TENDENCY")


class Aggregation(unittest.TestCase):
    a = [(110, 100), (130, 100), (95, 100), (120, 100)]
    b = [(80, 100), (70, 100), (105, 100), (90, 100), (60, 100)]

    def test_components_are_additive(self):
        pooled = components(self.a + self.b)
        summed = components(self.a) + components(self.b)
        self.assertEqual(pooled, summed)
        self.assertAlmostEqual(pooled.sbi, summed.sbi, places=12)

    def test_node_sbi_is_not_mean_of_leaf_sbi(self):
        node = (components(self.a) + components(self.b)).sbi
        mean_leaf = (components(self.a).sbi + components(self.b).sbi) / 2
        self.assertNotAlmostEqual(node, mean_leaf, places=3)

    def test_abs_must_be_taken_per_observation(self):
        # Wrong approach: |sum D| per item instead of sum |D| -> different SBI
        ca, cb = components(self.a), components(self.b)
        wrong = Components(ca.n + cb.n, ca.sum_d + cb.sum_d, abs(ca.sum_d) + abs(cb.sum_d),
                           ca.sum_fcst + cb.sum_fcst, ca.sum_act + cb.sum_act)
        self.assertNotAlmostEqual(wrong.sbi, (ca + cb).sbi, places=3)


class Window(unittest.TestCase):
    series = {b: (100 + b, 100) for b in range(1, 25)}

    def test_window_range(self):
        c = window_components(self.series, end_bucket=24, window=12)
        self.assertEqual(c.n, 12)
        self.assertEqual(c.sum_d, sum(range(13, 25)))

    def test_window_before_history(self):
        self.assertEqual(window_components(self.series, end_bucket=5, window=12).n, 5)

    def test_bad_window(self):
        with self.assertRaises(ValueError):
            window_components(self.series, 24, 0)


class WeightedPercentage(unittest.TestCase):
    def test_sbiwpc(self):
        biased = components([(150, 100)] * 12)      # |SBI| > 1, fcst 1800
        flat = components([(110, 100), (90, 100)] * 6)  # SBI 0, fcst 1200
        self.assertAlmostEqual(sbiwpc([biased, flat]), 1800 / 3000)

    def test_sbiwpc_uses_leaf_sbi(self):
        # Two opposite biased leaves: node SBI ~ 0 but SBIwpc = 100%
        over = components([(150, 100)] * 12)
        under = components([(50, 100)] * 12)
        self.assertLess(abs((over + under).sbi), 1)
        self.assertAlmostEqual(sbiwpc([over, under]), 1.0)

    def test_empty(self):
        self.assertIsNone(sbiwpc([]))

    def test_period_average(self):
        self.assertAlmostEqual(period_average([0.2, None, 0.4]), 0.3)
        self.assertIsNone(period_average([None]))


class Golden(unittest.TestCase):
    """Synthetic dataset + committed expected outputs must stay in sync."""

    def test_generator_is_deterministic(self):
        self.assertEqual(make_synthetic.generate(), make_synthetic.generate())

    def test_golden_files_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli.run(os.path.join(DATA, "synthetic_obs.csv"), 12, None, tmp)
            for name in ("expected_nodes.csv", "expected_wpc.csv"):
                with open(os.path.join(tmp, name)) as new, open(os.path.join(DATA, name)) as old:
                    self.assertEqual(new.read(), old.read(), name)

    def test_expected_bands(self):
        with open(os.path.join(DATA, "expected_nodes.csv")) as fh:
            rows = {r["node"]: r for r in csv.DictReader(fh)}
        self.assertEqual(rows["ITEM_OVER_1"]["band"], "OVER_EVIDENCE")
        self.assertEqual(rows["ITEM_NODATA"]["band"], "NO_DATA")
        self.assertEqual(rows["ITEM_FLAT_3"]["band"], "NONE")
        # pooling: category flagged although none of its items is
        self.assertEqual(rows["CAT_B"]["band"], "UNDER_EVIDENCE")


if __name__ == "__main__":
    unittest.main()
