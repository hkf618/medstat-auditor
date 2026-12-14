import json
import math
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "medstat-auditor" / "scripts" / "check_reported.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_reported import check_percent, check_z


class PercentChecks(unittest.TestCase):
    def test_agreement_with_integer_enumeration(self):
        for n in range(1, 31):
            for percent in range(0, 101):
                distances = [abs(Fraction(100 * k, n) - percent) for k in range(n + 1)]
                candidates = [k for k, d in enumerate(distances) if 2 * d <= 1]
                result = check_percent(str(percent), n)
                expected = [min(candidates), max(candidates)] if candidates else None
                self.assertEqual(result["possible_count_range"], expected)
                if candidates:
                    status = "compatible" if 2 * min(distances) < 1 else "rounding_dependent"
                    self.assertEqual(result["status"], status)

    def test_reported_count_and_precision(self):
        self.assertEqual(check_percent("23.3", 30, 7)["status"], "compatible")
        self.assertEqual(check_percent("23.3", 30, 8)["status"], "inconsistent")
        self.assertEqual(check_percent("18.0", 30)["status"], "inconsistent")
        self.assertEqual(check_percent("12", 8, 1)["status"], "rounding_dependent")
        self.assertEqual(check_percent("12.0", 8, 1)["status"], "inconsistent")

    def test_invalid_count_inputs(self):
        for args in [("18", 0), ("-1", 30), ("100.1", 30), ("10", 30, 31), ("NaN", 30)]:
            with self.assertRaises(ValueError):
                check_percent(*args)


class ZChecks(unittest.TestCase):
    def test_small_probability_thresholds(self):
        for text in ("2.2e-16", "2.2E−16", "0.00000000000000022"):
            self.assertEqual(check_z("8.50", text, "lt", "two")["status"], "compatible")
            self.assertEqual(check_z("8.00", text, "lt", "two")["status"], "inconsistent")

    def test_scientific_notation_keeps_printed_precision(self):
        self.assertEqual(check_z("3.00000000", "2.70e-3", "eq", "two")["status"], "compatible")
        self.assertEqual(check_z("3.00000000", "2.70000e-3", "eq", "two")["status"], "inconsistent")
        self.assertEqual(check_z("3.00000000", "2.70000e-3", "eq", "two")["reported_p"], "2.70000e-3")

    def test_invalid_probability_notation(self):
        for text in ("2.2e", "1e-999", "1e+2", "1e-2e-4", "NaNe-5", "2.2 e-16"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_z("8.50", text, "lt", "two")

    def test_threshold_and_precision(self):
        self.assertEqual(check_z("1.96", ".05", "lt", "two")["status"], "rounding_dependent")
        self.assertEqual(check_z("1.9600", ".05", "lt", "two")["status"], "rounding_dependent")
        self.assertEqual(check_z("1.96000", ".05", "lt", "two")["status"], "compatible")
        self.assertEqual(check_z("1.00", ".05", "lt", "two")["status"], "inconsistent")
        self.assertEqual(check_z("0.0", "1.00", "eq", "two")["possible_p_range"][1], 1.0)

    def test_known_values_and_directions(self):
        for z, tail, p in [("2.00", "two", .0455002638963584), ("−2.00", "lower", .0227501319481792),
                           ("-2.00", "upper", .977249868051821)]:
            result = check_z(z, str(round(p, 2)), "eq", tail)
            self.assertTrue(math.isclose(result["recomputed_p"], p, rel_tol=1e-14))
            self.assertLessEqual(result["possible_p_range"][0], p)
            self.assertGreaterEqual(result["possible_p_range"][1], p)

    def test_probability_bounds(self):
        for z in ["-20.00", "0.00", "20.00"]:
            for tail in ["lower", "upper", "two"]:
                self.assertEqual(check_z(z, "0", "le", tail)["status"], "inconsistent")
                self.assertEqual(check_z(z, "1", "gt", tail)["status"], "inconsistent")
        self.assertEqual(check_z("20.00", "1", "lt", "lower")["status"], "compatible")
        self.assertEqual(check_z("20.00", "1", "ge", "lower")["status"], "inconsistent")
        for p in ("-0.1", "1.1", "NaN"):
            with self.assertRaises(ValueError):
                check_z("2.00", p, "eq", "two")

    def test_cli_keeps_source(self):
        args = [sys.executable, str(SCRIPT), "z", "1.96", ".05", "--relation", "lt", "--tail", "two",
                "--source", "Table 3, row 1"]
        result = json.loads(subprocess.check_output(args))
        self.assertEqual(result["source"], "Table 3, row 1")
        self.assertEqual(result["status"], "rounding_dependent")


if __name__ == "__main__":
    unittest.main()
