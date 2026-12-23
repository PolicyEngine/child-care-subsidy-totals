"""Count Georgia families with a bill that each child care eligibility test keeps.

Georgia's Childcare and Parent Services program (CAPS) requires a new applicant
to belong to a priority group. The default dataset marks no family as already
enrolled, so the model treats every family as a new applicant. This script
counts the SPM units with a bill that have a covered child and meet the income
and activity tests, then those that also belong to a priority group.

Usage: PYTHONPATH=<policyengine-us tree> python ga_priority_groups.py OUT.json YEAR
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

import policyengine_us
from policyengine_us import Microsimulation
from policyengine_us.system import DEFAULT_DATASET

out, year = sys.argv[1], int(sys.argv[2])
GEORGIA_FIPS = 13
sim = Microsimulation()


def arr(variable, period=year):
    return np.asarray(sim.calculate(variable, period, map_to="spm_unit").values)


georgia = np.round(arr("state_fips")) == GEORGIA_FIPS
weight = arr("spm_unit_weight").astype(float)
billed = georgia & (arr("spm_unit_pre_subsidy_childcare_expenses") > 0)
months = {}
for month in ("01", "03", "10"):
    period = f"{year}-{month}"
    other_tests = (
        billed
        & (arr("ga_caps_eligible_child", period) > 0)
        & (arr("ga_caps_income_eligible", period) > 0)
        & (arr("ga_caps_activity_eligible", period) > 0)
    )
    both = other_tests & (arr("ga_caps_priority_group_eligible", period) > 0)
    months[period] = {
        "enrolled_units": float(
            weight[georgia & (arr("ga_caps_enrolled", period) > 0)].sum()
        ),
        "units_meeting_other_tests": float(weight[other_tests].sum()),
        "records_meeting_other_tests": int(other_tests.sum()),
        "units_also_in_priority_group": float(weight[both].sum()),
        "records_also_in_priority_group": int(both.sum()),
    }
commit = (
    os.environ.get("CC_COMMIT")
    or subprocess.run(
        ["git", "-C", policyengine_us.__path__[0], "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    ).stdout.strip()
)
result = {
    "year": year,
    "commit": commit,
    "dataset": DEFAULT_DATASET,
    "units_with_bill": float(weight[billed].sum()),
    "months": months,
}
Path(out).write_text(json.dumps(result, indent=1))
print(json.dumps(result, indent=1))
