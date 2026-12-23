"""Compare eligible families' bills with their fees where bills cap the payment.

With the full-time schedule, six programs pay almost nothing on the default
dataset. For each of those states in the loaded data, this script lists the SPM
units that are eligible in January and report a bill, then sets each unit's
annual bill beside the family fee the state charges over the year. It keeps
weighted totals only.

Usage: PYTHONPATH=<policyengine-us tree> python unpaid_eligible_bills.py OUT.json YEAR SCENARIO
"""

import json
import runpy
import sys
from pathlib import Path

import numpy as np

FEES = {
    "HI": "hi_ccap_copay",
    "MT": "mt_ccap_copay",
    "NE": "ne_child_care_subsidy_family_fee",
    "NV": "nv_ccdp_copay",
    "ND": "nd_ccap_copay",
    "OK": "ok_ccs_copay",
}

out = sys.argv[1]
run = runpy.run_path(str(Path(__file__).with_name("cc_gap.py")), run_name="__main__")
year, sim, weight, bill = run["year"], run["sim"], run["weight"], run["bill"]
state = run["state"]
report = {
    "year": year,
    "scenario": run["scenario"],
    "commit": run["commit"],
    "dataset": run["DEFAULT_DATASET"],
    "states": {},
}


def average(values, mask):
    return float(np.average(values[mask], weights=weight[mask])) if mask.any() else None


for code in sorted(set(FEES) & set(np.unique(state))):
    row = run["rows"][code]
    eligible = np.zeros(len(weight), bool)
    for name in row["eligibility_variables"]:
        eligible |= run["unit_flag"](name).astype(bool)
    here = (state == code) & eligible & (bill > 0)
    unpaid = here & ~(run["arr"](row["program"]).astype(float) > 0)
    fee = run["arr"](FEES[code]).astype(float)
    report["states"][code] = {
        "eligible_units_with_bill": float(weight[here].sum()),
        "unpaid_units": float(weight[unpaid].sum()),
        "unpaid_records": int(unpaid.sum()),
        "bill_per_unpaid_unit": average(bill, unpaid),
        "fee_per_unpaid_unit": average(fee, unpaid),
        "unpaid_units_with_bill_within_fee": float(
            weight[unpaid & (bill <= fee + 0.01)].sum()
        ),
    }
Path(out).write_text(json.dumps(report, indent=1))
print(json.dumps(report["states"], indent=1))
