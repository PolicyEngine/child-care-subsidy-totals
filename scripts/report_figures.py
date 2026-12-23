"""Compute the figures REPORT.md quotes from the committed runs and ACF tables.

Usage: python scripts/report_figures.py

It prints each figure in the form the report uses. tests/test_report_figures.py
fails when REPORT.md lacks one of them.
"""

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = {1: "Only Georgia", 3: "Three", 6: "Six", 16: "Sixteen", 28: "Twenty-eight"}
# Each state's own total for its program, from the documents REPORT.md links:
# spending in state fiscal year 2024, or for Colorado, the 2023-24 appropriation.
STATE_TOTALS = {"CT": 217_600_000, "CO": 162_100_000, "VT": 93_931_463}
CT_FAMILIES = 15_575  # Connecticut's monthly average, state fiscal year 2024
GROUPS = {
    "Pays from the file": "pays from the file",
    "Needs a care schedule": "needs a care schedule",
    "Bills below family fees": "bills below family fees",
    "Takes only priority groups": "pays little even with a large bill",
}


def read_json(path):
    return json.loads((ROOT / path).read_text())


def read_csv(path, key):
    with (ROOT / path).open(newline="") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def number(text):
    return float(text.replace(",", ""))


def billion(value, digits=2):
    return f"${value / 1e9:,.{digits}f} billion"


def million(value):
    return f"${value / 1e6:,.1f} million"


def figures():
    runs = {
        s: read_json(f"results/scenarios/main-{s}.json")
        for s in ("base", "ft-billed", "rate-billed")
    }
    shipped, schedule, large = (runs[s]["rows"] for s in runs)
    states = read_csv("results/state_mechanisms.csv", "state")
    acf = {
        name: read_csv(f"data/acf/{file}.csv", key)
        for name, file, key in (
            ("spending", "ccdf_table3a_fy2024", "State"),
            ("funds", "ccdf_table4a_fy2024", "State"),
            ("served", "ccdf_fy2024_table1_children_served", "state"),
        )
    }
    name = {s: row["name"] for s, row in states.items()}
    direct = {
        s: number(acf["spending"][n]["Direct  Services"]) for s, n in name.items()
    }
    total = {
        s: number(acf["spending"][n]["Total Expenditures"]) for s, n in name.items()
    }
    arp = {
        s: number(acf["funds"][n]["Discretionary ARP Supplemental 4/"])
        for s, n in name.items()
    }
    served = {s: int(number(acf["served"][n]["families"])) for s, n in name.items()}

    def add(column, members=states):
        return math.fsum(column[s] for s in members)

    def paid(rows, members=states, key="subsidy"):
        return math.fsum(rows[s][key] for s in members)

    out = {}
    model = paid(shipped)
    out["headline"] = [
        billion(model),
        billion(add(total)),
        billion(add(direct)),
        billion(add(total) - add(arp)),
        billion(add(direct) - model),
        f"{100 * (1 - model / add(direct)):.0f}%",
    ]
    members = {
        label: [s for s in states if states[s]["mechanism"] == mechanism]
        for label, mechanism in GROUPS.items()
    }
    members["All"] = list(states)
    out["groups"] = [
        f"| {label} | {len(group)} | "
        + " | ".join(
            f"{value / 1e6:,.1f}"
            for value in (
                paid(shipped, group),
                paid(schedule, group),
                paid(large, group),
                add(direct, group),
                add(total, group) - add(arp, group),
            )
        )
        + " |"
        for label, group in members.items()
    ]
    file_paid = members["Pays from the file"]
    capped = members["Bills below family fees"]
    unpaid = {}
    for path in sorted((ROOT / "results/unpaid_eligible_bills").glob("*.json")):
        unpaid |= json.loads(path.read_text())["states"]
    assert set(unpaid) == set(capped)
    for row in unpaid.values():
        assert row["unpaid_units_with_bill_within_fee"] == row["unpaid_units"]
    qualify = math.fsum(row["eligible_units_with_bill"] for row in unpaid.values())
    unpaid_units = math.fsum(row["unpaid_units"] for row in unpaid.values())
    per_unit = {
        key: math.fsum(
            r[f"{key}_per_unpaid_unit"] * r["unpaid_units"] for r in unpaid.values()
        )
        / unpaid_units
        for key in ("bill", "fee")
    }
    georgia = read_json("results/ga_priority_groups.json")["months"]["2026-03"]
    out["groups in words"] = [
        *(f"{WORDS[len(g)]} " for label, g in members.items() if label != "All"),
        billion(paid(schedule, members["Needs a care schedule"])),
        f"${paid(shipped, capped):,.0f} in all",
        f"{unpaid_units:,.0f} of the {qualify:,.0f}",
        f"${per_unit['bill']:,.0f} a year",
        f"${per_unit['fee']:,.0f}",
        million(paid(large, capped)),
    ]
    out["Georgia"] = [
        f"{georgia['units_meeting_other_tests']:,.0f}",
        f"${shipped['GA']['subsidy']:,.0f}",
    ]
    out["Connecticut"] = [
        million(schedule["CT"]["subsidy"]),
        billion(large["CT"]["subsidy"]),
        f"${shipped['CT']['subsidy'] / shipped['CT']['units_paid']:,.0f}",
        f"${STATE_TOTALS['CT'] / CT_FAMILIES:,.0f} a family",
        f"{CT_FAMILIES:,} families a month",
    ]
    above = sorted(
        (s for s in states if shipped[s]["subsidy"] > direct[s]),
        key=lambda s: -shipped[s]["subsidy"],
    )
    assert set(above) == {"CT", "CO", "VT"}
    out["states above ACF"] = [
        f"| {name[s]} | {shipped[s]['subsidy'] / 1e6:,.1f} | {direct[s] / 1e6:,.1f} "
        f"| {STATE_TOTALS[s] / 1e6:,.1f} | {shipped[s]['units_paid']:,.0f} | {served[s]:,} |"
        for s in above
    ] + [
        f"{name[s]} by {100 * (shipped[s]['subsidy'] / direct[s] - 1):.0f}%"
        for s in above
    ]
    every = [
        s
        for s in file_paid
        if round(
            100 * shipped[s]["units_paid"] / shipped[s]["units_eligible_jan_with_bill"]
        )
        == 100
    ]
    out["take-up"] = [
        f"{len(every)} of the {len(file_paid)}",
        f"{paid(shipped, file_paid, 'units_paid'):,.0f}",
        f"{add(served, file_paid):,.0f}",
    ]
    out["Vermont above its bills"] = [
        million(shipped["VT"]["subsidy_above_bill"]),
        million(shipped["VT"]["household_counted"]),
    ]
    out["largest records"] = [
        f"{100 * shipped[s]['top1_share']:.0f}% of {name[s]}'s"
        for s in ("CO", "VT", "CT")
    ]
    age = read_json("results/bill_split_by_age.json")
    out["bill split by age"] = [
        f"${age['assigned_by_age']['13-17'] / 1e9:,.1f} billion",
        f"${age['reported_spending_units_with_child'] / 1e9:,.1f} billion",
    ]
    before, after = (
        read_json(f"results/open_pull_requests/10691-{side}.json")["rows"]["NC"]
        for side in ("base", "head")
    )
    out["North Carolina's need test"] = [
        f"from {million(before['subsidy'])} to {million(after['subsidy'])}",
        f"only {('no', 'one', 'two', 'three', 'four', 'five')[before['records_paid']]} "
        "North Carolina records",
        f"{100 * before['top1_share']:.0f}% of the state's total",
        f"shows {million(shipped['NC']['subsidy'])}",
    ]
    before, after = (
        read_json(f"results/open_pull_requests/10690-{side}.json")["rows"]["CO"]
        for side in ("base", "head")
    )
    out["Colorado's activity test"] = [
        f"from {million(before['subsidy'])} to {million(after['subsidy'])}"
    ]
    capped_run = {
        run: read_json(f"results/open_pull_requests/10723-head-{run}.json")["rows"][
            "CO"
        ]
        for run in ("base", "rate_billed")
    }
    out["Colorado's county rates"] = [
        f"accounts for {billion(large['CO']['subsidy'], 1)}",
        f"falls to {million(capped_run['rate_billed']['subsidy'])}",
        f"a total of {million(capped_run['base']['subsidy'])}",
    ]
    sweep = {
        row["state"]: row for row in read_json("results/teen_share_sweep.json")["rows"]
    }
    assert len(sweep) == 51
    moved = [s for s, row in sweep.items() if row["low_charge_difference"] > 1]
    assert "DC" in moved
    out["teenager's charge"] = [
        f"In at least {len(moved) - 1} states and DC",
        f"gets ${sweep['CT']['low_charge_without_teen_charge']:,.0f}.",
        f"rises to ${sweep['CT']['low_charge_with_teen_charge']:,.0f}",
    ]
    return out


if __name__ == "__main__":
    for label, values in figures().items():
        print(label)
        for value in values:
            print("  ", value)
