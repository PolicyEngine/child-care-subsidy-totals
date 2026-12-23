"""Add the 24 group runs of each scenario into one national file.

Each group holds whole states, so a state's row comes from one run and the
national totals are sums over the groups.

Usage: python merge_groups.py GROUP_DIR OUT_DIR
"""

import json
import sys
from pathlib import Path

SCENARIOS = ("base", "ft_billed", "ft_all", "rate_billed", "rate_all")
GROUPS, STATES, UNITS = 24, 51, 59_900


def merge(runs):
    first = runs[0]
    rows, national = {}, dict.fromkeys(first["national"], 0)
    for run in runs:
        for key in ("year", "scenario", "commit", "dataset"):
            assert run[key] == first[key], (key, run[key])
        for state, row in run["rows"].items():
            if row["household_records"]:
                assert state not in rows, state
                rows[state] = row
            else:
                assert row["subsidy"] == 0, state
        for key, value in run["national"].items():
            national[key] += value
    assert (
        abs(sum(r["subsidy"] for r in rows.values()) - national["child_care_subsidies"])
        < 1
    )
    return {
        "year": first["year"],
        "scenario": first["scenario"],
        "dataset": first["dataset"],
        "smoke_subsample": first["smoke_subsample"],
        "commit": first["commit"],
        "state_groups": len(runs),
        "national": national,
        "rows": dict(sorted(rows.items())),
    }


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for scenario in SCENARIOS:
        runs = [
            json.loads(p.read_text())
            for p in sorted(source.glob(f"{scenario}-g*.json"))
        ]
        assert len(runs) == GROUPS, (scenario, len(runs))
        result = merge(runs)
        assert len(result["rows"]) == STATES and result["national"]["records"] == UNITS
        path = out / f"main-{scenario.replace('_', '-')}.json"
        path.write_text(json.dumps(result, indent=1))
        print(scenario, f"{result['national']['child_care_subsidies'] / 1e6:,.1f}")


if __name__ == "__main__":
    main()
