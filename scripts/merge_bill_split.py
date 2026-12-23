"""Add the 24 group runs of bill_split_by_age.py into one national file.

Usage: python merge_bill_split.py GROUP_DIR OUT.json
"""

import json
import sys
from pathlib import Path

GROUPS = 24


def add(values):
    if isinstance(values[0], dict):
        return {key: add([value[key] for value in values]) for key in values[0]}
    return sum(values)


runs = [
    json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("base-g*.json"))
]
assert len(runs) == GROUPS, len(runs)
result = {key: runs[0][key] for key in ("year", "dataset", "commit")}
for key in result:
    assert all(run[key] == result[key] for run in runs), key
result |= {key: add([run[key] for run in runs]) for key in runs[0] if key not in result}
Path(sys.argv[2]).write_text(json.dumps(result, indent=1))
print(json.dumps(result, indent=1))
