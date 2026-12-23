"""Compare qualified_exempt.yaml with every county plan parsed into PARSED.json.

The yaml starts on October 1, 2024, so the plans from before then are only counted.

Usage: python -I check_exempt.py PARSED.json QUALIFIED_EXEMPT.yaml
"""
import json
import sys
from datetime import date
from decimal import Decimal

import yaml

parsed_path, yaml_path = sys.argv[1], sys.argv[2]
parsed = json.load(open(parsed_path))
table = {k: v for k, v in yaml.safe_load(open(yaml_path)).items() if k in ("UNDER_5", "AGE_5_AND_OVER")}


def in_force(values, day):
    starts = sorted(values)
    latest = [s for s in starts if s <= day]
    return Decimal(str(values[latest[-1] if latest else starts[0]]))


FIRST = date(2024, 10, 1)
mismatches = checked = earlier = 0
for county, plans in parsed["exempt"].items():
    for start, cells in plans.items():
        day = date.fromisoformat(start)
        if day < FIRST:
            earlier += 1
            continue
        for band in ("UNDER_5", "AGE_5_AND_OVER"):
            want = Decimal(cells[band])
            got = in_force(table[band][county], day)
            checked += 1
            if want != got:
                mismatches += 1
                print("MISMATCH", county, start, band, "plan", want, "yaml", got, cells.get("file"))
print("checked", checked, "mismatches", mismatches, "plans before", FIRST, earlier)
print("counties in yaml", {band: len(counties) for band, counties in table.items()}, "counties parsed", len(parsed["exempt"]))
sys.exit(bool(mismatches))
