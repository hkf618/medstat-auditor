import json
import subprocess
import sys
import unittest
from decimal import Decimal
from itertools import product
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "medstat-auditor" / "scripts" / "check_reported.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_reported import check_wald_ci


class WaldCenterChecks(unittest.TestCase):
    def test_confirmed_scale_matters_even_inside_the_limits(self):
        for scale, good, bad in (("log", "1.20", "1.30"), ("linear", "1.30", "1.20")):
            match = check_wald_ci(good, "0.80", "1.80", scale)
            self.assertEqual(match["status"], "compatible")
            self.assertEqual(Decimal(match["implied_center_approx"]), Decimal(good))
            self.assertEqual(check_wald_ci(bad, "0.80", "1.80", scale)["status"], "inconsistent")

    def test_negative_estimate_and_zero_crossing(self):
        result = check_wald_ci("−0.50", "-1.40", "0.40", "linear")
        self.assertEqual(result["status"], "compatible")
        self.assertEqual(result["possible_center_range_approx"], ["-0.505", "-0.495"])
        self.assertEqual(check_wald_ci("0.51", "-1.40", "0.40", "linear")["status"], "inconsistent")

    def test_rounding_all_three_numbers_and_preserving_trailing_zeros(self):
        result = check_wald_ci("1.21", "0.80", "1.80", "log")
        self.assertEqual(result["status"], "rounding_dependent")
        self.assertGreater(Decimal(result["possible_center_range_approx"][1]), Decimal("1.205"))
        self.assertEqual(check_wald_ci("1.210", "0.80", "1.80", "log")["status"], "inconsistent")
        self.assertEqual(check_wald_ci("1.21", "0.800", "1.800", "log")["status"], "inconsistent")

    def test_ties_and_small_differences_use_exact_arithmetic(self):
        # The two rounding intervals touch at 0.905.
        self.assertEqual(check_wald_ci(".91", ".80", "1.00", "linear")["status"], "rounding_dependent")
        self.assertEqual(check_wald_ci(".90", ".80", "1.01", "linear")["status"], "rounding_dependent")
        for scale in ("linear", "log"):
            result = check_wald_ci("1.000000000000000003", "0.999999999999999999",
                                   "1.000000000000000001", scale)
            self.assertEqual(result["status"], "inconsistent")

    def test_unequal_precision_does_not_reverse_unrounded_bounds(self):
        for scale in ("linear", "log"):
            for point, lo, hi in (("1.0025", "1.00", "1.001"), ("1.9980", "1.999", "2.00")):
                self.assertEqual(check_wald_ci(point, lo, hi, scale)["status"], "inconsistent")

    def test_forward_rounded_examples_never_flagged_inconsistent(self):
        # Construct symmetric intervals first, then round each field independently.
        units = (Decimal("0.1"), Decimal("0.01"), Decimal("0.001"))
        for start, width in product(range(13, 140, 7), (13, 39, 149)):
            lo, hi = Decimal(start) / 100, Decimal(start + width) / 100
            for scale, center in (("linear", (lo + hi) / 2), ("log", (lo * hi).sqrt())):
                for precisions in product(units, repeat=3):
                    args = [str(x.quantize(unit)) for x, unit in zip((center, lo, hi), precisions)]
                    result = check_wald_ci(*args, scale)
                    self.assertIn(result["status"], ("compatible", "rounding_dependent"), (args, scale))

    def test_invalid_or_indeterminate_inputs(self):
        for values in (("1.0", "0", "1.8", "log"), ("0.00", ".01", ".10", "log"),
                       ("1.0", "-.2", "1.8", "log"), ("1.0", "1.80", ".80", "linear"),
                       ("1.0", "1", "1", "linear"), ("1.0", ".8", "1.8", "auto"),
                       ("1.0", "<.8", "1.8", "linear"), ("NaN", ".8", "1.8", "linear")):
            with self.subTest(values=values), self.assertRaises(ValueError):
                check_wald_ci(*values)

    def test_cli_requires_scale_and_retains_source_and_evidence(self):
        args = [sys.executable, "-B", str(SCRIPT), "wald-ci", "1.20", "0.80", "1.80"]
        missing = subprocess.run(args, capture_output=True)
        self.assertEqual(missing.returncode, 2)
        self.assertIn(b"--scale", missing.stderr)
        result = json.loads(subprocess.check_output(args + ["--scale", "log", "--source", "Table A"]))
        for field, expected in (("estimate", "1.20"), ("lower", "0.80"), ("upper", "1.80"),
                                ("scale", "log"), ("source", "Table A"), ("status", "compatible")):
            self.assertEqual(result[field], expected)


if __name__ == "__main__":
    unittest.main()
