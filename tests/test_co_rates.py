"""gen_co_rate_params.py's files pass both checkers, and an edited rate fails."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "results/colorado/co_rates_parsed.json"
RATES = "policyengine_us/parameters/gov/states/co/ccap/rates"


def run(script, *args):
    command = [sys.executable, "-I", ROOT / "scripts/co_rates" / script, *args]
    return subprocess.run(command, capture_output=True, text=True)


@pytest.fixture
def rates(tmp_path):
    assert run("gen_co_rate_params.py", PARSED, tmp_path).returncode == 0
    return tmp_path / RATES


def check(rates):
    licensed = run(
        "check_licensed.py",
        PARSED,
        rates / "licensed_center.yaml",
        rates / "licensed_home.yaml",
    )
    exempt = run("check_exempt.py", PARSED, rates / "qualified_exempt.yaml")
    return licensed, exempt


def test_generated_files_match_the_parsed_rates(rates):
    licensed, exempt = check(rates)
    assert licensed.returncode == 0, licensed.stdout
    assert "checked 2688 mismatches 0 yaml-only 0" in licensed.stdout
    assert exempt.returncode == 0, exempt.stdout
    assert "checked 300 mismatches 0" in exempt.stdout


@pytest.mark.parametrize(
    "name, old, new, failing",
    [
        ("licensed_center.yaml", "2025-10-01: 76.71", "2025-10-01: 76.72", 0),
        ("qualified_exempt.yaml", "2024-10-01: 21.16", "2024-10-01: 21.17", 1),
    ],
)
def test_a_changed_rate_fails_its_checker(rates, name, old, new, failing):
    text = (rates / name).read_text()
    assert old in text
    (rates / name).write_text(text.replace(old, new, 1))
    results = check(rates)
    assert results[failing].returncode == 1
    assert results[1 - failing].returncode == 0
