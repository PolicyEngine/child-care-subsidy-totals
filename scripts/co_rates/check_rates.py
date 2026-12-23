"""Check PolicyEngine US's three Colorado rate files against the parsed rates.

Usage: python -I check_rates.py PARSED.json RATES_DIR

RATES_DIR is policyengine_us/parameters/gov/states/co/ccap/rates in a checkout.
Each file must hold exactly the rates we expect: the same age bands, quality
tiers, counties, start dates and amounts, with none missing and none extra. The
script lists every difference and exits with an error if it finds one.

- Licensed rates start on October 1, 2024 and October 1, 2025, the dates of the
  two state tables.
- Qualified exempt rates start on October 1, 2024. A county has a later date
  only where one of its plans changed the rate.
"""

import json
import sys
from decimal import Decimal
from pathlib import Path

import yaml

FIRST = "2024-10-01"


def flatten(node, path=()):
    """Turn nested mappings into {(key, ..., date): amount}."""
    if not isinstance(node, dict):
        return {path: Decimal(str(node))}
    rates = {}
    for key, value in node.items():
        rates.update(flatten(value, (*path, str(key))))
    return rates


def expected_licensed(parsed, kind):
    rates = {}
    for start, cells in parsed["state"].items():
        for key, amount in cells.items():
            county, provider, band, tier = key.split("|")
            if provider == kind:
                rates[(band, tier, county, start)] = Decimal(amount)
    return rates


def expected_exempt(parsed):
    rates = {}
    for county, plans in parsed["exempt"].items():
        for band in ("UNDER_5", "AGE_5_AND_OVER"):
            previous = None
            for start in sorted(plans):
                amount = Decimal(plans[start][band])
                if start >= FIRST and amount != previous:
                    rates[(band, county, start)] = amount
                    previous = amount
    return rates


def main(parsed_path, rates_dir):
    parsed = json.loads(Path(parsed_path).read_text())
    expected = {
        "licensed_center.yaml": expected_licensed(parsed, "CENTER"),
        "licensed_home.yaml": expected_licensed(parsed, "HOME"),
        "qualified_exempt.yaml": expected_exempt(parsed),
    }
    failed = False
    for name, want in expected.items():
        tree = yaml.safe_load((Path(rates_dir) / name).read_text())
        got = flatten({k: v for k, v in tree.items() if k not in ("description", "metadata")})
        differences = [key for key in sorted(want.keys() | got.keys()) if want.get(key) != got.get(key)]
        for key in differences:
            print(name, " ".join(key), "expected", want.get(key), "found", got.get(key))
        print(f"{name}: {len(want)} rates expected, {len(differences)} differences")
        failed = failed or bool(differences)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
