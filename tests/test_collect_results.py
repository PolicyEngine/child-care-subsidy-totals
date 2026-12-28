import json
import runpy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts/collect_results.py"
collect = runpy.run_path(str(SCRIPT))
COMMIT = "a" * 40
STATES = ["AK", "HI", "NY"]


@pytest.fixture
def runs(tmp_path):
    folder = tmp_path / "runs"
    for name in ("unpaid", "georgia"):
        (folder / name).mkdir(parents=True)
    for state, group in collect["UNPAID"].items():
        data = {"commit": COMMIT, "states": {state: {}}}
        (folder / f"unpaid/ft_billed-g{group:02d}.json").write_text(json.dumps(data))
    (folder / "georgia/base-g14.json").write_text(json.dumps({"commit": COMMIT}))
    write_sweep(folder, [{"state": state} for state in STATES])
    scenarios = tmp_path / "results/scenarios"
    scenarios.mkdir(parents=True)
    base = {"commit": COMMIT, "rows": {state: {} for state in STATES}}
    (scenarios / "main-base.json").write_text(json.dumps(base))
    (folder / "two_child_cases.txt").write_text(f"policyengine_us at {COMMIT}\n")
    return folder


def write_sweep(folder, rows):
    data = {"commit": COMMIT, "rows": rows}
    (folder / "teen_share_sweep.json").write_text(json.dumps(data))


def run(runs, commit=COMMIT):
    results = runs.parent / "results"
    collect["collect_others"](runs, results)
    collect["check_commit"](results, commit)
    return {str(p.relative_to(results)) for p in results.rglob("*") if p.is_file()}


def test_files_take_the_paths_the_repository_uses(runs):
    committed = SCRIPT.parents[1] / "results"
    files = run(runs)
    assert len(files) == 10
    assert all((committed / file).is_file() for file in files)


@pytest.mark.parametrize(
    "missing",
    [
        "unpaid/ft_billed-g07.json",
        "georgia/base-g14.json",
        "teen_share_sweep.json",
        "two_child_cases.txt",
    ],
)
def test_a_missing_file_stops_it(runs, missing):
    (runs / missing).unlink()
    with pytest.raises(FileNotFoundError):
        run(runs)


@pytest.mark.parametrize(
    "last",
    [
        [],
        [{"state": "NY", "error": "x"}],
        [{"state": "HI"}],
        [{"state": "XX"}],
        [{"state": "NY"}, {"state": "NY"}],
    ],
)
def test_a_failed_absent_repeated_or_unknown_state_stops_it(runs, last):
    write_sweep(runs, [{"state": "AK"}, {"state": "HI"}, *last])
    with pytest.raises(AssertionError):
        run(runs)


def test_a_file_from_another_commit_stops_it(runs):
    with pytest.raises(AssertionError):
        run(runs, "b" * 40)
