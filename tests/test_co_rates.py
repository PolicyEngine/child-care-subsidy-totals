"""gen_co_rate_params.py writes the parsed rates and no others, and the parser needs every plan."""

import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "results/colorado/co_rates_parsed.json"
RATES = "policyengine_us/parameters/gov/states/co/ccap/rates"


def run(script, *args):
    command = [sys.executable, "-I", ROOT / "scripts/co_rates" / script, *args]
    return subprocess.run(command, capture_output=True, text=True)


def flatten(node, path=()):
    """Turn nested mappings into {(key, ..., date): amount}."""
    if not isinstance(node, dict):
        return {path: Decimal(str(node))}
    return {k: v for key, value in node.items() for k, v in flatten(value, (*path, str(key))).items()}


def test_generated_files_hold_the_parsed_rates_and_no_others(tmp_path):
    parsed = json.loads(PARSED.read_text())
    expected = {"licensed_center": {}, "licensed_home": {}, "qualified_exempt": {}}
    for start, cells in parsed["state"].items():
        for key, amount in cells.items():
            county, provider, band, tier = key.split("|")
            expected[f"licensed_{provider.lower()}"][(band, tier, county, start)] = Decimal(amount)
    # An exempt rate has a later date only where one of the county's plans changed it.
    for county, plans in parsed["exempt"].items():
        for band in ("UNDER_5", "AGE_5_AND_OVER"):
            previous = None
            for start in sorted(date for date in plans if date >= "2024-10-01"):
                amount = Decimal(plans[start][band])
                if amount != previous:
                    expected["qualified_exempt"][(band, county, start)] = amount
                previous = amount
    assert [len(rates) for rates in expected.values()] == [1536, 1152, 160]

    result = run("gen_co_rate_params.py", PARSED, tmp_path)
    assert result.returncode == 0, result.stderr
    for name, rates in expected.items():
        tree = yaml.safe_load((tmp_path / RATES / f"{name}.yaml").read_text())
        del tree["description"], tree["metadata"]
        assert flatten(tree) == rates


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
