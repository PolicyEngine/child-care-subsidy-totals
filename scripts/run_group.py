"""Run one of this folder's scripts on one group of whole states.

A run on the whole default dataset can need more than 16 GB of memory. This
script splits the states into 24 groups of similar size, writes one group's
households to a temporary file at unchanged weights, and runs SCRIPT on it.
Each group takes about 2 GB. New York and Virginia sit in different groups.

Usage:
    PYTHONPATH=<policyengine-us tree> python run_group.py \
        DATASET.h5 GROUP OUT_DIR SCRIPT YEAR SCENARIO...

It writes OUT_DIR/<scenario>-g<group>.json. GROUP runs from 0 to 23, and -1
prints the groups.
"""

import gc
import json
import os
import runpy
import sys
from pathlib import Path

import pandas as pd

GROUPS = 24
NEW_YORK, VIRGINIA = 36, 51
KEEP_APART = {NEW_YORK: VIRGINIA, VIRGINIA: NEW_YORK}
ENTITIES = ("tax_unit", "spm_unit", "family", "marital_unit")


def state_groups(state_fips):
    """Put each state, largest first, in the group with the fewest households."""
    groups = [[] for _ in range(GROUPS)]
    sizes = [0] * GROUPS
    counts = state_fips.value_counts().sort_index()
    for fips, count in counts.sort_values(ascending=False, kind="stable").items():
        allowed = [
            i for i in range(GROUPS) if KEEP_APART.get(int(fips)) not in groups[i]
        ]
        smallest = min(allowed, key=lambda i: sizes[i])
        groups[smallest].append(int(fips))
        sizes[smallest] += int(count)
    return groups


def plain_text(table):
    """Store text as objects: pandas 3.0.0 can't write its own text type.

    The text reads back as it was. The nullable "string" type would not, so it
    stays, and pandas 3.0.0 stops on it.
    """
    text = [name for name, dtype in table.dtypes.items() if dtype == "str"]
    return table.astype(dict.fromkeys(text, object))


def cut(source, states, target):
    """Write the households of the given states, and the people in them."""
    with pd.HDFStore(source, "r") as store:
        household = store["household"]
        household = household[household.state_fips.isin(states)].copy()
        person = store["person"]
        mine = person.person_household_id.isin(household.household_id)
        tables = {
            "_time_period": store["_time_period"],
            "household": household,
            "person": person[mine].copy(),
        }
        for entity in ENTITIES:
            ids = person.loc[mine, f"person_{entity}_id"].unique()
            assert not set(ids) & set(person.loc[~mine, f"person_{entity}_id"])
            table = store[entity]
            tables[entity] = table[table[f"{entity}_id"].isin(ids)].copy()
            assert len(tables[entity]) == len(ids)
    with pd.HDFStore(target, "w", complevel=5, complib="blosc") as store:
        for name, table in tables.items():
            if isinstance(table, pd.DataFrame):
                table = plain_text(table)
            store.put(name, table)


def main():
    source, group, out_dir, script, year = sys.argv[1:6]
    scenarios, group, out_dir = sys.argv[6:], int(group), Path(out_dir)
    with pd.HDFStore(source, "r") as store:
        groups = state_groups(store["household"].state_fips)
    if group < 0:
        print(json.dumps(groups))
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"tmp-g{group:02d}-{os.getpid()}.h5"
    try:
        cut(source, groups[group], target)
        gc.collect()
        from policyengine_us import Microsimulation

        Microsimulation.default_dataset = str(target)
        for scenario in scenarios:
            done = out_dir / f"{scenario}-g{group:02d}.json"
            part = done.with_suffix(".part")
            sys.argv = [script, str(part), year, scenario]
            runpy.run_path(script, run_name="__main__").clear()
            gc.collect()
            part.replace(done)
    finally:
        target.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
