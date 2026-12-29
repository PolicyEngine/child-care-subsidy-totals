"""Turn one full set of runs into the files that results/ holds.

Usage: python -I collect_results.py RUNS RESULTS ACF_DIR COMMIT

RUNS holds groups/, split/, unpaid/, georgia/, teen_share_sweep.json and
two_child_cases.txt. The script stops if a file is missing, if a state's
program failed, or if a file comes from another PolicyEngine US commit.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
UNPAID = {"HI": 7, "NE": 13, "OK": 17, "NV": 18, "MT": 20, "ND": 21}


def merge(script, *args):
    subprocess.run([sys.executable, "-I", HERE / script, *args], check=True)


def collect_others(runs, results):
    """Copy the files that need no merging to their paths in results/."""
    (results / "unpaid_eligible_bills").mkdir(parents=True, exist_ok=True)
    (results / "vermont").mkdir(exist_ok=True)
    for state, group in UNPAID.items():
        source = runs / "unpaid" / f"ft_billed-g{group:02d}.json"
        assert state in json.loads(source.read_text())["states"], source
        shutil.copy(source, results / "unpaid_eligible_bills" / f"{state}.json")
    shutil.copy(runs / "georgia/base-g14.json", results / "ga_priority_groups.json")
    sweep = json.loads((runs / "teen_share_sweep.json").read_text())["rows"]
    failed = [row["state"] for row in sweep if "error" in row]
    assert not failed, failed
    base = json.loads((results / "scenarios/main-base.json").read_text())["rows"]
    swept = sorted(row["state"] for row in sweep)
    assert swept == sorted(base), f"swept {swept}, not {sorted(base)}"
    shutil.copy(runs / "teen_share_sweep.json", results)
    shutil.copy(runs / "two_child_cases.txt", results / "vermont")


def check_commit(results, commit):
    """Every file must come from the commit, so no run mixes two models."""
    for path in results.rglob("*.json"):
        assert json.loads(path.read_text())["commit"] == commit, path
    first = (results / "vermont/two_child_cases.txt").read_text().splitlines()[0]
    assert first == f"policyengine_us at {commit}", first


def main():
    runs, results, acf, commit = sys.argv[1:]
    runs, results = Path(runs), Path(results)
    (results / "scenarios").mkdir(parents=True)
    merge("merge_groups.py", runs / "groups", results / "scenarios")
    merge("merge_bill_split.py", runs / "split", results / "bill_split_by_age.json")
    merge(
        "classify_states.py",
        results / "scenarios",
        acf,
        results / "state_mechanisms.csv",
        results / "state_mechanisms.md",
    )
    collect_others(runs, results)
    check_commit(results, commit)


if __name__ == "__main__":
    main()
