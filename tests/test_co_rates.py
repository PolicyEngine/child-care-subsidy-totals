"""check_rates.py passes the generated files and fails any that differ."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "results/colorado/co_rates_parsed.json"
RATES = "policyengine_us/parameters/gov/states/co/ccap/rates"
CENTER, HOME, EXEMPT = "licensed_center.yaml", "licensed_home.yaml", "qualified_exempt.yaml"


def run(script, *args):
    command = [sys.executable, "-I", ROOT / "scripts/co_rates" / script, *args]
    return subprocess.run(command, capture_output=True, text=True)


@pytest.fixture
def rates(tmp_path):
    result = run("gen_co_rate_params.py", PARSED, tmp_path)
    assert result.returncode == 0, result.stderr
    return tmp_path / RATES


def test_generated_files_match_the_parsed_rates(rates):
    result = run("check_rates.py", PARSED, rates)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.count(", 0 differences") == 3


def edit(path, pattern, replacement):
    text, count = re.subn(pattern, replacement, path.read_text(), count=1, flags=re.M)
    assert count == 1
    path.write_text(text)


ADAMS = r"^( *)ADAMS_COUNTY_CO:\n"
# In both state tables, some cells keep the same rate from 2024 to 2025.
SAME_RATE = r"^ *2024-10-01: (\S+)\n(?= *2025-10-01: \1$)"


@pytest.mark.parametrize(
    "name, pattern, replacement",
    [
        pytest.param(CENTER, "2025-10-01: 76.71", "2025-10-01: 76.72", id="center-changed"),
        pytest.param(HOME, "2025-10-01: 60.9$", "2025-10-01: 60.91", id="home-changed"),
        pytest.param(EXEMPT, "2024-10-01: 21.16", "2024-10-01: 21.17", id="exempt-changed"),
        pytest.param(EXEMPT, "2025-10-01: 40.24", "2025-10-01: 40.25", id="exempt-later-changed"),
        pytest.param(CENTER, SAME_RATE, "", id="center-first-date-missing"),
        pytest.param(HOME, SAME_RATE, "", id="home-first-date-missing"),
        pytest.param(EXEMPT, "2024-10-01: 21.16", "2025-01-01: 21.16", id="exempt-first-date-moved"),
        pytest.param(EXEMPT, "^( *)2024-10-01: 21.16", r"\g<0>\n\g<1>2026-12-01: 1", id="exempt-extra-date"),
        pytest.param(CENTER, "^( *)2025-10-01: 76.71", r"\g<0>\n\g<1>2026-12-01: 1", id="center-extra-date"),
        pytest.param(EXEMPT, ADAMS + r".*\n", "", id="exempt-county-missing"),
        pytest.param(EXEMPT, ADAMS, r"\1OTHER_COUNTY_CO:\n\1  2024-10-01: 1\n\g<0>", id="exempt-extra-county"),
        pytest.param(CENTER, "^( *)TIER_3:", r"\1TIER_9:", id="center-tier-renamed"),
        pytest.param(EXEMPT, "^UNDER_5:", "AGE_9:\n  ADAMS_COUNTY_CO:\n    2024-10-01: 1\nUNDER_5:", id="exempt-extra-band"),
    ],
)
def test_an_edited_file_fails(rates, name, pattern, replacement):
    edit(rates / name, pattern, replacement)
    result = run("check_rates.py", PARSED, rates)
    assert result.returncode == 1, result.stdout + result.stderr
    assert result.stderr == ""
    for other in {CENTER, HOME, EXEMPT} - {name}:
        assert re.search(rf"^{other}: \d+ rates expected, 0 differences$", result.stdout, re.M)


def test_the_parser_stops_when_plans_are_missing(tmp_path):
    ages = {
        "CENTER": ["0-18 months", "18-36 months", "36 months to 6 years", "School Age"],
        "HOME": ["0-24 months", "24 months to 6 years", "School Age"],
    }
    bands = {
        "CENTER": ["MONTHS_0_TO_18", "MONTHS_18_TO_36", "MONTHS_36_TO_YEARS_6", "SCHOOL_AGE"],
        "HOME": ["MONTHS_0_TO_24", "MONTHS_24_TO_YEARS_6", "SCHOOL_AGE"],
    }
    tiers = {"TIER_1_2": "Tier 1 & Tier 2", "TIER_3": "Tier 3", "TIER_4_5": "Tier 4 & Tier 5"}
    (tmp_path / "raw").mkdir()
    for start, cells in json.loads(PARSED.read_text())["state"].items():
        lines = []
        for key, amount in cells.items():
            county, kind, band, tier = key.split("|")
            county = county.removesuffix("_COUNTY_CO").replace("_", " ").title()
            age = ages[kind][bands[kind].index(band)]
            lines.append(f"{county}  {kind}  {age}  {tiers[tier]}  ${amount}")
        (tmp_path / f"raw/rates_eff_{start}.txt").write_text("\n".join(lines))
    out = tmp_path / "out.json"
    result = run("parse_co_rates.py", tmp_path, out)
    assert result.returncode == 1, result.stderr
    assert result.stdout.count("listed in sources.tsv but missing") == 158
    assert not out.exists()
