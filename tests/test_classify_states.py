import csv
import json
import runpy
import shutil
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/classify_states.py"
RESULTS = ROOT / "results"
RUNS = RESULTS / "scenarios"
ACF = ROOT / "data/acf"
OUTPUTS = ("state_mechanisms.csv", "state_mechanisms.md")
TABLES = {
    "ccdf_table3a_fy2024.csv": ("State", ("Direct  Services", "Total Expenditures")),
    "ccdf_table4a_fy2024.csv": ("State", ("Discretionary ARP Supplemental 4/",)),
    "ccdf_fy2024_table1_children_served.csv": ("state", ("families",)),
}


def run_classifier(output, runs=RUNS, sources=ACF, *, optimize=False):
    flags = ["-I", "-O"] if optimize else ["-I"]
    return subprocess.run(
        [sys.executable, *flags, SCRIPT, runs, sources, *(output / f for f in OUTPUTS)],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture(scope="module")
def classifier(tmp_path_factory):
    output = tmp_path_factory.mktemp("classifier")
    argv = [SCRIPT, RUNS, ACF, *(output / f for f in OUTPUTS)]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "argv", list(map(str, argv)))
        return runpy.run_path(str(SCRIPT))


@pytest.fixture
def synthetic_runs(tmp_path, classifier):
    runs = tmp_path / "runs"
    runs.mkdir()
    totals = {
        "base": {"AL": 10_000, "AK": 9_999.99, "AZ": 9_999.99, "AR": 9_999.99},
        "ft-billed": {"AL": 1_000_000, "AK": 1_000_000, "AZ": 999_999.99, "AR": 999_999.99},
        "rate-billed": {"AL": 1_000_000, "AK": 1_000_000, "AZ": 1_000_000, "AR": 999_999.99},
        "ft-all": {"AR": 2_000_000},
        "rate-all": {"AR": 2_000_000},
    }
    for scenario, subsidies in totals.items():
        rows = {
            state: dict(
                subsidy=subsidies.get(state, 0), records_paid=1,
                units_paid=1, bill_of_paid_units=1_000,
            )
            for state in classifier["NAMES"]
        }
        run = dict(
            commit="a" * 40, smoke_subsample=None, year=2026, dataset="synthetic",
            rows=rows, national={"child_care_subsidies": sum(subsidies.values())},
        )
        (runs / f"main-{scenario}.json").write_text(json.dumps(run))
    return runs


def test_regeneration(tmp_path):
    result = run_classifier(tmp_path)
    assert result.returncode == 0, result.stderr
    for name in OUTPUTS:
        assert (tmp_path / name).read_bytes() == (RESULTS / name).read_bytes(), name


def test_mechanism_thresholds(tmp_path, synthetic_runs):
    result = run_classifier(tmp_path, synthetic_runs)
    assert result.returncode == 0, result.stderr
    with (tmp_path / OUTPUTS[0]).open(newline="") as handle:
        labels = {row["state"]: row["mechanism"] for row in csv.DictReader(handle)}
    assert labels["AL"] == "pays from the file"
    assert labels["AK"] == "needs a care schedule"
    assert labels["AZ"] == "bills below family fees"
    assert labels["AR"] == "pays little even with a large bill"
    assert "### Pays little even with a large bill" in (tmp_path / OUTPUTS[1]).read_text()


def test_average_bill_holds_for_less_than_one_weighted_unit(tmp_path, synthetic_runs):
    path = synthetic_runs / "main-ft-billed.json"
    run = json.loads(path.read_text())
    run["rows"]["AZ"].update(units_paid=0.01, bill_of_paid_units=20)
    run["rows"]["AR"].update(units_paid=0, bill_of_paid_units=0)
    path.write_text(json.dumps(run))
    result = run_classifier(tmp_path, synthetic_runs)
    assert result.returncode == 0, result.stderr
    with (tmp_path / OUTPUTS[0]).open(newline="") as handle:
        bills = {
            row["state"]: float(row["bill_per_paid_unit_ft_billed"])
            for row in csv.DictReader(handle)
        }
    assert bills["AZ"] == 2_000
    assert bills["AR"] == 0


@pytest.mark.parametrize("raw, expected", [
    (" $1,234.50 ", 1234.5), ("0", 0.0), ("", 0.0), ("--", 0.0), ("not a number", 0.0),
])
def test_number(classifier, raw, expected):
    assert classifier["number"](raw) == expected


def test_source_join_and_numeric_cells(classifier):
    names = {name.strip().upper(): state for state, name in classifier["NAMES"].items()}
    assert len(names) == 51
    fallbacks = []
    for filename, (key, columns) in TABLES.items():
        with (ACF / filename).open(newline="") as handle:
            reader = csv.DictReader(handle)
            counts = Counter()
            for row in reader:
                name = row[key].strip().upper()
                if name not in names:
                    continue
                counts[name] += 1
                for column in columns:
                    raw = row[column]
                    try:
                        expected = float(str(raw).replace(",", "").replace("$", "").strip())
                    except ValueError:
                        fallbacks.append((filename, reader.line_num, names[name], column, raw))
                        expected = 0.0
                    assert classifier["number"](raw) == expected
        assert {name: counts[name] for name in names} == dict.fromkeys(names, 1), filename
    assert fallbacks == []


@pytest.fixture
def source_copy(tmp_path):
    return shutil.copytree(ACF, tmp_path / "acf")


@pytest.mark.parametrize("filename, column", [
    (filename, column)
    for filename, (key, columns) in TABLES.items()
    for column in (key, *columns)
])
@pytest.mark.parametrize("change", ["rename", "remove"])
def test_required_column_is_rejected(tmp_path, source_copy, filename, column, change):
    path = source_copy / filename
    with path.open(newline="") as handle:
        rows = list(csv.reader(handle))
    index = rows[0].index(column)
    if change == "rename":
        rows[0][index] = "renamed"
    else:
        for row in rows:
            del row[index]
    with path.open("w", newline="") as handle:
        csv.writer(handle).writerows(rows)
    result = run_classifier(tmp_path, sources=source_copy)
    assert result.returncode != 0
    assert column in result.stderr
    assert not any((tmp_path / name).exists() for name in OUTPUTS)


@pytest.mark.parametrize("change, error", [
    ("truncate", "missing field 'families'"),
    ("duplicate", "duplicate state ALABAMA"),
])
def test_malformed_source_row_is_rejected(tmp_path, source_copy, change, error):
    path = source_copy / "ccdf_fy2024_table1_children_served.csv"
    with path.open(newline="") as handle:
        rows = list(csv.reader(handle))
    if change == "truncate":
        row = next(row for row in rows[1:] if row[0].strip().upper() == "ALABAMA")
        del row[1:]
    else:
        rows.append(["  alabama  ", "1", "1"])
    with path.open("w", newline="") as handle:
        csv.writer(handle).writerows(rows)
    result = run_classifier(tmp_path, sources=source_copy)
    assert result.returncode != 0
    assert error in result.stderr
    assert not any((tmp_path / name).exists() for name in OUTPUTS)


@pytest.mark.parametrize("key, value", [("commit", "b" * 40), ("smoke_subsample", "100")])
@pytest.mark.parametrize("optimize", [False, True], ids=["normal", "optimized"])
def test_invalid_scenarios_are_rejected(tmp_path, synthetic_runs, key, value, optimize):
    path = synthetic_runs / "main-rate-all.json"
    run = json.loads(path.read_text())
    run[key] = value
    path.write_text(json.dumps(run))
    result = run_classifier(tmp_path, synthetic_runs, optimize=optimize)
    assert result.returncode != 0
    assert not any((tmp_path / name).exists() for name in OUTPUTS)


def test_markdown_ratio_rounding(classifier):
    money_half = Decimal("0.005")
    ratio_half = Decimal("0.0005")
    states = []
    for line in (RESULTS / OUTPUTS[1]).read_text().splitlines():
        if not line.startswith("| ") or line.startswith("| State |"):
            continue
        state, base, _, _, direct, _, ratio, *_ = line.split("|")[1:-1]
        states.append(state.strip())
        base, direct, ratio = (
            Decimal(cell.replace(",", "").strip()) for cell in (base, direct, ratio)
        )
        assert direct > money_half, state
        lowest = max(0, base - money_half) / (direct + money_half)
        highest = (base + money_half) / (direct - money_half)
        assert lowest <= ratio + ratio_half and ratio - ratio_half <= highest, state
    assert sorted(states) == sorted(classifier["NAMES"])
