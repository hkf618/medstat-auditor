import json
import subprocess
import sys
import unittest
from decimal import Decimal
from itertools import product
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "medstat-auditor" / "scripts" / "check_reported.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_reported import check_diagnostic


class DiagnosticTableChecks(unittest.TestCase):
    cells = dict(tp=36, fp=9, fn=4, tn=51)

    def test_metrics_retain_distinct_denominators_and_reported_precision(self):
        cases = dict(sensitivity=("90.0", 36, 40), specificity=("85.0", 51, 60),
                     ppv=("80.0", 36, 45), npv=("92.7", 51, 55), accuracy=("87.0", 87, 100))
        reported = {k: v[0] for k, v in cases.items()}
        result = check_diagnostic(**self.cells, total=100, unit="percent", reported=reported)
        self.assertEqual(result["cells"], self.cells)
        self.assertEqual(result["total"], 100)
        for name, expected in cases.items():
            item = result["metrics"][name]
            self.assertEqual((item["reported"], item["numerator"], item["denominator"]), expected)
            self.assertEqual(item["status"], "compatible")
        self.assertAlmostEqual(float(result["metrics"]["npv"]["recomputed_approx"]), 92.727272727)

    def test_swapped_denominators_and_unreported_metrics(self):
        result = check_diagnostic(**self.cells, unit="proportion",
                                  reported=dict(sensitivity=".80", ppv="0.90", npv=".927"))
        statuses = {k: v["status"] for k, v in result["metrics"].items()}
        self.assertEqual(statuses, dict(sensitivity="inconsistent", ppv="inconsistent", npv="compatible"))
        self.assertEqual(result["metrics"]["sensitivity"]["recomputed_approx"], "0.9")

    def test_ties_and_trailing_zeros(self):
        for text, unit, status in (("12", "percent", "rounding_dependent"),
                                   ("13", "percent", "rounding_dependent"),
                                   ("12.0", "percent", "inconsistent"),
                                   (".12", "proportion", "rounding_dependent"),
                                   (".125", "proportion", "compatible"),
                                   (".120", "proportion", "inconsistent")):
            result = check_diagnostic(tp=1, fp=2, fn=7, tn=10, unit=unit, reported={"sensitivity": text})
            self.assertEqual(result["metrics"]["sensitivity"]["status"], status, (text, unit))

    def test_zero_denominator_does_not_suppress_other_metrics(self):
        result = check_diagnostic(tp=0, fp=0, fn=8, tn=12, unit="percent",
                                  reported=dict(ppv="0", sensitivity="0", specificity="100"))
        metrics = result["metrics"]
        self.assertEqual(metrics["ppv"]["status"], "not_assessable")
        self.assertEqual(metrics["ppv"]["reason"], "zero_denominator")
        self.assertIsNone(metrics["ppv"]["recomputed_approx"])
        self.assertEqual(metrics["sensitivity"]["status"], "compatible")
        self.assertEqual(metrics["specificity"]["status"], "compatible")

    def test_small_tables_against_independent_binary_observations(self):
        # Reconstruct synthetic (test, reference) pairs and count agreements in
        # each subgroup instead of using the checker's cell formulas.
        for tp, fp, fn, tn in product(range(5), repeat=4):
            rows = [(1, 1)]*tp + [(1, 0)]*fp + [(0, 1)]*fn + [(0, 0)]*tn
            if not rows:
                continue
            groups = dict(sensitivity=[row for row in rows if row[1]],
                          specificity=[row for row in rows if not row[1]],
                          ppv=[row for row in rows if row[0]],
                          npv=[row for row in rows if not row[0]], accuracy=rows)
            for unit, factor in (("percent", 100), ("proportion", 1)):
                expected = {}
                reported = {}
                for name, group in groups.items():
                    correct = sum(a == b for a, b in group)
                    expected[name] = (correct, len(group))
                    reported[name] = (format(Decimal(factor * correct) / len(group), ".2f")
                                      if group else "0")
                result = check_diagnostic(tp=tp, fp=fp, fn=fn, tn=tn, unit=unit, reported=reported)
                for name, (count, size) in expected.items():
                    item = result["metrics"][name]
                    self.assertEqual((item["numerator"], item["denominator"]), (count, size))
                    if size:
                        self.assertIn(item["status"], ("compatible", "rounding_dependent"))
                    else:
                        self.assertEqual(item["status"], "not_assessable")

    def test_invalid_cells_totals_and_units(self):
        options = dict(self.cells, unit="percent", reported={"accuracy": "87"})
        for change in (dict(tp=-1), dict(fn=3.5), dict(fp=True), dict(tp=0, fp=0, fn=0, tn=0),
                       dict(total=99), dict(total=100.0), dict(unit="auto"), dict(unit="proportion"),
                       dict(reported={}), dict(reported={"auc": ".80"}), dict(reported={"ppv": 80}),
                       dict(reported={"ppv": "80%"}), dict(reported={"npv": "-1"}),
                       dict(reported={"accuracy": "100.01"}), dict(reported={"ppv": "<80"})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_diagnostic(**dict(options, **change))

    def test_cli_source_partial_metrics_and_required_inputs(self):
        args = [sys.executable, "-B", str(SCRIPT), "diagnostic", "--tp", "36", "--fp", "9",
                "--fn", "4", "--tn", "51", "--ppv", "80.0"]
        result = json.loads(subprocess.check_output(args + ["--unit", "percent", "--source", "Table D"]))
        self.assertEqual(result["source"], "Table D")
        self.assertEqual(list(result["metrics"]), ["ppv"])
        self.assertEqual(result["metrics"]["ppv"]["reported"], "80.0")
        for invalid in (args, args[:-2] + ["--unit", "percent"],
                        args[:-4] + ["--unit", "percent", "--ppv", "80"],
                        args + ["--unit", "percent", "--tp", "19"],
                        args + ["--unit", "percent", "--ppv", "90.0"]):
            error = subprocess.run(invalid, capture_output=True)
            self.assertEqual(error.returncode, 2)
            self.assertFalse(error.stdout)


if __name__ == "__main__":
    unittest.main()
