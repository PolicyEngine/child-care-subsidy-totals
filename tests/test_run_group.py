import runpy
from pathlib import Path

import pandas as pd

SCRIPT = Path(__file__).parents[1] / "scripts/run_group.py"
group = runpy.run_path(str(SCRIPT))


def test_cut_keeps_the_states_rows_unchanged(tmp_path):
    household = pd.DataFrame(
        {"household_id": [1, 2, 3], "state_fips": [37, 8, 37], "county": list("xyz")}
    )
    person = pd.DataFrame(
        {
            "person_household_id": [1, 2, 3, 3],
            "name": ["a", "b", None, "d"],
            "weight": [0.1, 0.2, 0.3, 0.4],
        }
    )
    for entity in group["ENTITIES"]:
        person[f"person_{entity}_id"] = [1, 2, 3, 3]
    as_objects = {"county": object}
    with pd.HDFStore(tmp_path / "all.h5", "w") as store:
        store.put("household", household.astype(as_objects))
        store.put("person", person.astype({"name": object}))
        store.put("_time_period", pd.Series([2024]))
        for entity in group["ENTITIES"]:
            store.put(entity, pd.DataFrame({f"{entity}_id": [1, 2, 3]}))
    group["cut"](tmp_path / "all.h5", [37], tmp_path / "group.h5")
    with pd.HDFStore(tmp_path / "group.h5", "r") as store:
        kept_households, kept_people = store["household"], store["person"]
        assert store["spm_unit"].spm_unit_id.tolist() == [1, 3]
    pd.testing.assert_frame_equal(kept_households, household.iloc[[0, 2]])
    pd.testing.assert_frame_equal(kept_people, person.iloc[[0, 2, 3]])


def test_only_the_default_text_type_is_converted():
    table = pd.DataFrame(
        {"a": ["x", None], "b": pd.array(["x", None], dtype="string"), "c": [1.0, 2.0]}
    )
    plain = group["plain_text"](table)
    assert plain.a.dtype == object
    assert plain.b.dtype == table.b.dtype and plain.c.dtype == table.c.dtype
