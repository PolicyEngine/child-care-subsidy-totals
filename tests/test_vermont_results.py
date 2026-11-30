"""Check the saved Vermont comparison without downloading the model dataset."""

import json
import unittest
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
REVISION = "9eb16e23e19520dde5fe7b686c981994200a7293"


class VermontResultsTest(unittest.TestCase):
    def test_aggregate_impact(self):
        before = json.loads(
            (RESULTS / "fixes/base-040fe5686c.json").read_text(encoding="utf-8")
        )
        after = json.loads(
            (RESULTS / f"fixes/vt-{REVISION[:10]}.json").read_text(encoding="utf-8")
        )
        self.assertEqual(after["commit"], REVISION)
        for key in ("year", "dataset", "scenario", "smoke_subsample"):
            self.assertEqual(after[key], before[key], key)
        self.assertEqual(after["year"], 2026)
        self.assertEqual(after["rows"].keys(), before["rows"].keys())
        for state, row in before["rows"].items():
            if state != "VT":
                self.assertEqual(after["rows"][state], row, state)

        for region in ("VT", "national"):
            with self.subTest(region=region):
                old = before["impact"][region]
                new = after["impact"][region]
                self.assertAlmostEqual(
                    new["child_care_subsidies"], old["child_care_subsidies"], delta=1
                )
                lost_benefits = (
                    old["household_child_care_subsidies"]
                    - new["household_child_care_subsidies"]
                )
                added_expenses = new["childcare_expenses"] - old["childcare_expenses"]
                self.assertGreater(added_expenses, 0)
                self.assertAlmostEqual(added_expenses, lost_benefits, delta=1)
                self.assertLess(
                    new["household_net_income"], old["household_net_income"]
                )
                self.assertGreater(
                    new["spm_unit_net_income"], old["spm_unit_net_income"]
                )
                for key in old:
                    if "spm_poverty_rate_" in key:
                        self.assertEqual(new[key], old[key], key)

    def test_synthetic_case_totals(self):
        lines = (
            (RESULTS / f"vermont/two_child_cases_{REVISION[:10]}.txt")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        self.assertEqual(lines[0], f"policyengine_us at {REVISION}")
        # S2 leaves $360 - ($495 - $200) due at the infant's center.
        # S3b applies only the preschool payment of $439 - $300 to the bill.
        self.assertEqual(
            [line for line in lines[1:] if not line.startswith(" ")],
            [
                "S2: state pays 734.00, family owes 65.00, counted 620.00 a week",
                "S2b: state pays 634.00, family owes 405.00, counted 395.00 a week",
                "S3: state pays 389.00, family owes 200.00, counted 250.00 a week",
                "S3b: state pays 139.00, family owes 211.00, counted 139.00 a week",
            ],
        )
