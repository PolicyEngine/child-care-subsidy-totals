"""Reproduce the Nebraska bill fallback with a synthetic household.

Run with PYTHONPATH set to the PolicyEngine US checkout named in sources.md:
    PYTHONPATH=<checkout> python scripts/ne_fallback_case.py

Assume a single 30-year-old parent with wage income only, two dependent US
citizen children without special needs, and a rural licensed center at the
base rate. The preschooler attends eight hours a day, five days a week and
21 days a month. The teen has no care schedule. Use model defaults for all
other inputs, including assets, enrollment and redetermination.
"""

import subprocess
from pathlib import Path

import policyengine_us
from policyengine_us import Simulation

YEAR = 2026
MONTH = f"{YEAR}-01"


def build_simulation():
    members = ["parent", "preschooler", "teen"]
    situation = {
        "people": {
            "parent": {"age": {YEAR: 30}, "employment_income": {YEAR: 20_000}},
            "preschooler": {
                "age": {YEAR: 3},
                "is_tax_unit_dependent": {YEAR: True},
                "immigration_status": {YEAR: "CITIZEN"},
                "ne_child_care_subsidy_provider_type": {MONTH: "CENTER"},
                "ne_child_care_subsidy_quality_tier": {MONTH: "BASE"},
                "childcare_hours_per_day": {YEAR: 8},
                "childcare_days_per_week": {YEAR: 5},
                "childcare_attending_days_per_month": {YEAR: 21},
            },
            "teen": {
                "age": {YEAR: 15},
                "is_tax_unit_dependent": {YEAR: True},
                "immigration_status": {YEAR: "CITIZEN"},
            },
        },
        "tax_units": {"tax_unit": {"members": members}},
        "spm_units": {
            "spm_unit": {
                "members": members,
                "spm_unit_pre_subsidy_childcare_expenses": {YEAR: 24_000},
            }
        },
        "families": {"family": {"members": members}},
        "marital_units": {"marital_unit": {"members": ["parent"]}},
        "households": {
            "household": {
                "members": members,
                "state_name": {YEAR: "NE"},
                "ne_child_care_subsidy_location": {YEAR: "RURAL"},
            }
        },
    }
    return Simulation(situation=situation)


if __name__ == "__main__":
    root = Path(policyengine_us.__file__).resolve().parent.parent
    head = subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True)
    print(f"policyengine_us at {head.strip()}")
    payment = build_simulation().calculate("ne_child_care_subsidy", MONTH)[0]
    print(f"Nebraska fallback case ({MONTH}): state pays {payment:.2f} a month")
