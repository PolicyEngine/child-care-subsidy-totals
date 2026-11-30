"""Check the report's parent fee estimates against the aggregate run files."""

import json
import unittest
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results" / "fixes"


class ColoradoParentFeeReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads((RESULTS / "base-040fe5686c.json").read_text())
        cls.parent_fee = json.loads((RESULTS / "co-fee-366c0b6dae.json").read_text())

    def test_runs_use_the_same_inputs(self):
        for run in (self.baseline, self.parent_fee):
            self.assertEqual(run["year"], 2026)
            self.assertEqual(run["scenario"], "base")
            self.assertIsNone(run["smoke_subsample"])
        self.assertEqual(self.baseline["dataset"], self.parent_fee["dataset"])

    def test_subsidy_change_is_in_colorado(self):
        before = self.baseline["rows"]
        after = self.parent_fee["rows"]
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual(len(after), 51)

        self.assertEqual(round(before["CO"]["subsidy"] / 1e6, 1), 270.7)
        self.assertEqual(round(after["CO"]["subsidy"] / 1e6, 1), 203.9)
        self.assertEqual(
            (before["CO"]["records_paid"], after["CO"]["records_paid"]), (19, 8)
        )
        for state in before.keys() - {"CO"}:
            with self.subTest(state=state):
                self.assertEqual(before[state], after[state])

    def test_national_impacts_at_reported_precision(self):
        before = self.baseline["impact"]["national"]
        after = self.parent_fee["impact"]["national"]
        expected_changes_in_millions = {
            "childcare_expenses": 66.8,
            "cdcc": 6.1,
            "snap": 0.8,
            "household_net_income": -59.9,
        }
        for metric, expected in expected_changes_in_millions.items():
            with self.subTest(metric=metric):
                self.assertEqual(
                    round((after[metric] - before[metric]) / 1e6, 1), expected
                )
        for run in (before, after):
            self.assertEqual(round(run["spm_poverty_rate_all"] * 100, 2), 14.52)
