"""Check REPORT.md against the committed aggregates. Run with Python 3.

Round after aggregating. External citations, scenario inputs absent from the
JSON metadata, and claims that require matched records are outside this check.
"""

import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MILLION = 1_000_000
SCALE = {None: 1, "million": MILLION, "billion": 1_000 * MILLION}
STATES = dict(zip(
    ("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS "
     "MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY").split(),
    ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|"
     "District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|"
     "Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|"
     "Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|"
     "New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|"
     "Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|"
     "Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming").split("|"),
))
WORDS = {"two": 2, "three": 3, "six": 6, "eight": 8, "seventeen": 17, "twenty-eight": 28}
FIGURE = re.compile(
    r"(?<![\w#])\$?(\d[\d,]*(?:\.\d+)?)(?: (billion|million)\b)?%?"
    r"|\b(" + "|".join(WORDS) + r")\b",
    re.IGNORECASE,
)


def read_json(path):
    return json.loads((ROOT / path).read_text())


def read_csv(path, key):
    with (ROOT / path).open(newline="") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def main():
    report = (ROOT / "REPORT.md").read_text().splitlines()
    failures = []
    checked = 0

    def check(anchor, *values):
        nonlocal checked
        matches = [(i, line) for i, line in enumerate(report, 1) if anchor in line]
        if len(matches) != 1:
            failures.append(f"Expected one REPORT.md line containing {anchor!r}")
            return
        line_number, line = matches[0]
        prose = re.sub(r"\[[^\]]*\]\([^)]*\)", "", line)
        figures = list(FIGURE.finditer(prose))
        if len(figures) != len(values):
            failures.append(f"REPORT.md:{line_number}: unexpected number of figures")
            return
        for figure, value in zip(figures, values):
            if value is None:
                continue
            checked += 1
            number, scale, word = figure.groups()
            if word:
                stated, rounded = WORDS[word.lower()], round(value)
            else:
                number = number.replace(",", "")
                places = len(number.partition(".")[2])
                stated = float(number)
                rounded = round(value / SCALE[scale.lower() if scale else None], places)
            if stated != rounded:
                failures.append(
                    f"REPORT.md:{line_number}: {figure[0]} disagrees with "
                    f"{value:,.12g} (rounds to {rounded:,g} in the stated unit)"
                )

    def require(condition, message):
        if not condition:
            failures.append(message)

    base = read_json("results/scenarios/main-base.json")
    shipped = base["rows"]
    schedule = read_json("results/scenarios/main-ft-billed.json")["rows"]
    large = read_json("results/scenarios/main-rate-billed.json")["rows"]
    mechanisms = read_csv("results/state_mechanisms.csv", "state")
    spending_path = Path("data/acf/ccdf_table3a_fy2024.csv")
    spending = read_csv(spending_path, "State")
    funding = read_csv("data/acf/ccdf_table4a_fy2024.csv", "State")
    served = read_csv("data/acf/ccdf_fy2024_table1_children_served.csv", "state")
    total = {s: float(spending[name]["Total Expenditures"]) for s, name in STATES.items()}
    direct = {s: float(spending[name]["Direct  Services"]) for s, name in STATES.items()}
    arp = {s: float(funding[name]["Discretionary ARP Supplemental 4/"]) for s, name in STATES.items()}
    families = {s: int(served[name]["families"]) for s, name in STATES.items()}
    group_names = ("Pays from the file", "Needs a care schedule", "Capped by small bills")
    file_paid, needs_schedule, capped = groups = [
        [s for s in STATES if mechanisms[s]["mechanism"] == name.lower()]
        for name in group_names
    ]

    model = base["national"]["child_care_subsidies"]
    acf_total, acf_direct, acf_arp = (math.fsum(column.values()) for column in (total, direct, arp))
    year = base["year"]
    fiscal_year = int(spending_path.stem[-4:])
    dataset_year = int(re.search(r"populace_us_(\d{4})\.h5", base["dataset"])[1])
    check("# Child care subsidies", year)
    check("We estimate that PolicyEngine US pays", model, year, dataset_year,
          len(STATES) - 1, acf_total, fiscal_year, acf_direct, acf_total - acf_arp,
          acf_direct - model, 100 * (1 - model / acf_direct))
    check("- It records no hours", len(needs_schedule))
    check("## Three groups", len(groups))
    check("PolicyEngine US models", len(STATES) - 1, year, 2, None, None, None, None, None,
          len(groups))
    for label, states in zip((*group_names, "All"), (*groups, STATES)):
        dollars = [math.fsum(run[s]["subsidy"] for s in states) for run in (shipped, schedule, large)]
        dollars += [math.fsum(direct[s] for s in states), math.fsum(total[s] - arp[s] for s in states)]
        check(f"| {label} |", len(states), *(value / MILLION for value in dollars))

    bills = [schedule[s]["bill_of_paid_units"] / schedule[s]["units_paid"]
             for s in capped if schedule[s]["units_paid"] > 0]
    capped_schedule = math.fsum(schedule[s]["subsidy"] for s in capped)
    check("Seventeen programs", len(file_paid), math.fsum(shipped[s]["subsidy"] for s in file_paid),
          len(needs_schedule), math.fsum(schedule[s]["subsidy"] for s in needs_schedule),
          len(capped), math.fsum(shipped[s]["subsidy"] for s in capped), MILLION,
          min(bills), max(bills), None, len(capped), math.fsum(large[s]["subsidy"] for s in capped))
    require(capped_schedule < MILLION, "Scheduled capped programs must pay less than $1 million")
    require(all(shipped[s]["subsidy_no_bill"] == 0 for s in file_paid),
            "File-paying programs report payments to units without a bill")
    require(all(shipped[s]["subsidy"] == 0 for s in needs_schedule),
            "Schedule-dependent programs report payments in the base run")

    check("A program that pays the lesser", shipped["CT"]["subsidy"], schedule["CT"]["subsidy"],
          large["CT"]["subsidy"], None)
    check("## Three states", sum(shipped[s]["subsidy"] > direct[s] for s in STATES))
    focus = ("CT", "CO", "VT")
    check("Our estimate exceeds ACF", *(100 * (shipped[s]["subsidy"] / direct[s] - 1)
          for s in focus), fiscal_year)
    for s in focus:
        require(shipped[s]["units_paid"] > families[s],
                f"{s} model units no longer exceed ACF families served")
        check(f"| {STATES[s]} |", shipped[s]["subsidy"] / MILLION, direct[s] / MILLION,
              shipped[s]["units_paid"], families[s])
    ratios = {s: 100 * shipped[s]["units_paid"] / shipped[s]["units_eligible_jan_with_bill"]
              for s in file_paid if shipped[s]["units_eligible_jan_with_bill"] > 0}
    check("Connecticut's and Colorado's among them",
          sum(round(r) == 100 for r in ratios.values()), len(file_paid), 100,
          shipped["CT"]["subsidy"] / shipped["CT"]["units_paid"],
          direct["CT"] / families["CT"])
    require(all(round(ratios[s]) == 100 for s in ("CT", "CO")),
            "Connecticut or Colorado no longer rounds to 100% of eligible billed units")
    vt = shipped["VT"]
    check("Since December", None, None, vt["subsidy_above_bill"], vt["subsidy"], vt["household_counted"])
    check("A few records carry", *(100 * shipped[s]["top1_share"] for s in ("CO", "VT", "CT")))

    fixes = [read_json(f"results/fixes/{name}.json") for name in
             ("base-040fe5686c", "co-6e93ee2a21", "nc-9cd97f594a", "nh-caec9d8a80")]
    old, old_nc, old_nh = (fixes[0]["rows"][s] for s in ("CO", "NC", "NH"))
    co, nc, nh = (run["rows"][s] for run, s in zip(fixes[1:], ("CO", "NC", "NH")))
    check("Colorado's Department", old["subsidy"], co["subsidy"],
          old["records_paid"] - co["records_paid"], old["records_paid"],
          old["units_paid"] - co["units_paid"], old["units_paid"])
    check("| Pull request |", year)
    check("| [policyengine-us#10690]", old["subsidy"], co["subsidy"])
    check("| [policyengine-us#10691]", old_nc["subsidy"], nc["subsidy"])
    check("| [policyengine-us#10679]", None, old_nh["subsidy"] - nh["subsidy"])
    impact, co_impact, nc_impact, _ = [run["impact"]["national"] for run in fixes]
    check("In the Colorado and North Carolina runs", co_impact["snap"] - impact["snap"],
          nc_impact["snap"] - impact["snap"])
    for branch in (co_impact, nc_impact):
        for key, rate in impact.items():
            if "poverty_rate" in key:
                # compare_impact.py displays rates to six decimal places.
                require(round(branch[key], 6) == round(rate, 6),
                        f"National {key} changed: {rate} -> {branch[key]}")

    check("paid units in",
          math.fsum(shipped[s]["units_paid"] for s in file_paid), year, len(file_paid),
          sum(families[s] for s in file_paid), fiscal_year)
    age = read_json("results/bill_split_by_age.json")
    teen_band = "13-17"
    under_age = max(int(band.split("-")[1]) for band in age["assigned_by_age"]) + 1
    check("The model splits", under_age, *map(int, teen_band.split("-")), age["assigned_by_age"][teen_band],
          age["reported_spending_units_with_child"], None)
    check("The model's SPM net income", None, old_nc["subsidy"] - nc["subsidy"],
          nc_impact["spm_unit_net_income"] - impact["spm_unit_net_income"])
    check("When the model's Nebraska rates", *([None] * 10), shipped["NE"]["subsidy"])

    if failures:
        raise SystemExit("\n".join(failures))
    print(f"{checked} report figures match the committed aggregates.")


if __name__ == "__main__":
    main()
