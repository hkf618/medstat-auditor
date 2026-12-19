import json
import math
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "medstat-auditor" / "scripts" / "check_reported.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_reported import check_integer_mean, check_percent, check_z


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


class IntegerMeanChecks(unittest.TestCase):
    def test_integer_sum_enumeration(self):
        # Try every final digit pattern over one unit. Compare exact distances
        # to synthetic sums directly, without using the checker's bounds or gcd.
        for digits in (1, 2):
            scale = 10**digits
            for n in range(1, 106):
                found_impossible = False
                flags = set()
                for k in range(scale):
                    printed = "0." + str(k).zfill(digits)
                    result = check_integer_mean(printed, n)
                    distances = [2 * abs(s * scale - k * n) for s in range(-n, 2*n + 1)]
                    sums = [i - n for i, delta in enumerate(distances) if delta <= n]
                    expected = [sums[0], sums[-1]] if sums else None
                    self.assertEqual(result["possible_sum_range"], expected, (printed, n))
                    status = "inconsistent" if not sums else (
                        "compatible" if min(distances) < n else "rounding_dependent")
                    self.assertEqual(result["status"], status, (printed, n))
                    flags.add(result["can_exclude_means"])
                    found_impossible |= not sums
                self.assertEqual(flags, {found_impossible}, (digits, n))

    def test_mean_precision_and_denominator(self):
        self.assertEqual(check_integer_mean("2.29", 7)["possible_sum_range"], [16, 16])
        self.assertEqual(check_integer_mean("2.30", 7)["status"], "inconsistent")
        self.assertEqual(check_integer_mean("2.3", 7)["status"], "compatible")
        self.assertEqual(check_integer_mean("2.30", 10)["status"], "compatible")
        self.assertEqual(check_integer_mean("−2.29", 7)["possible_sum_range"], [-16, -16])
        self.assertEqual(check_integer_mean("1.00", 400)["possible_sum_range"], [398, 402])
        self.assertFalse(check_integer_mean("1.00", 400)["can_exclude_means"])
        self.assertFalse(check_integer_mean("2", 1)["can_exclude_means"])

    def test_ties_are_not_errors(self):
        for mean in (".12", ".13", "-.12", "−.13"):
            self.assertEqual(check_integer_mean(mean, 8)["status"], "rounding_dependent")
        self.assertFalse(check_integer_mean("0.2", 8)["can_exclude_means"])
        self.assertTrue(check_integer_mean("0.20", 8)["can_exclude_means"])

    def test_invalid_mean_inputs(self):
        for args in (("2.3", 0), ("2.3", -1), ("2.3", 7.5), ("2.3", True),
                     ("~2.3", 7), ("2.3%", 7), ("NaN", 7), ("2.3e1", 7)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_integer_mean(*args)

    def test_cli_integer_mean(self):
        result = json.loads(subprocess.check_output(
            [sys.executable, str(SCRIPT), "integer-mean", "2.30", "7", "--source", "Table 2"]))
        self.assertEqual(result, dict(check="integer-mean", source="Table 2", mean="2.30",
                                     denominator=7, possible_sum_range=None,
                                     can_exclude_means=True, status="inconsistent"))


class ZChecks(unittest.TestCase):
    def test_small_probability_thresholds(self):
        for text in ("2.2e-16", "2.2E−16", "0.00000000000000022",
                     "2.2 × 10⁻¹⁶", "2.2×10^-16", "2.2\u202f×\u200910^−16"):
            self.assertEqual(check_z("8.50", text, "lt", "two")["status"], "compatible")
            self.assertEqual(check_z("8.00", text, "lt", "two")["status"], "inconsistent")

    def test_scientific_notation_keeps_printed_precision(self):
        self.assertEqual(check_z("3.00000000", "2.70e-3", "eq", "two")["status"], "compatible")
        self.assertEqual(check_z("3.00000000", "2.70000e-3", "eq", "two")["status"], "inconsistent")
        self.assertEqual(check_z("3.00000000", "2.70000e-3", "eq", "two")["reported_p"], "2.70000e-3")

    def test_invalid_probability_notation(self):
        for text in ("2.2e", "1e-999", "1e+2", "1e-2e-4", "NaNe-5", "2.2 e-16",
                     "2.2×10-16", "2.2×10⁻¹6", "2.2×10⁻", "2.2×10^-301", "2.2×10⁻³⁰¹",
                     "2.2×10⁻¹⁶%", "2.2\n×10⁻¹⁶", "2.2×10¹⁶", "2.2×10^⁻¹⁶", "2.2×1016"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_z("8.50", text, "lt", "two")

    def test_printed_powers_keep_mantissa_and_original_text(self):
        for text, expected in (("2.70 × 10⁻³", "compatible"), ("2.70000×10^-3", "inconsistent")):
            result = check_z("3.00000000", text, "eq", "two")
            self.assertEqual(result["reported_p"], text)
            self.assertEqual(result["status"], expected)
        self.assertEqual(check_z("0.00", ".05×10⁺¹", "eq", "lower")["status"], "compatible")

    def test_cli_printed_power(self):
        result = json.loads(subprocess.check_output(
            [sys.executable, str(SCRIPT), "z", "8.50", "2.2 × 10⁻¹⁶", "--relation", "lt", "--tail", "two"]))
        self.assertEqual(result["reported_p"], "2.2 × 10⁻¹⁶")
        self.assertEqual(result["relation"], "lt")
        self.assertEqual(result["status"], "compatible")

    def test_z_help_on_legacy_windows_console(self):
        help_text = subprocess.check_output(
            [sys.executable, str(SCRIPT), "z", "--help"], env=dict(os.environ, PYTHONIOENCODING="gbk"))
        self.assertIn(b"2.2e-16", help_text)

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
