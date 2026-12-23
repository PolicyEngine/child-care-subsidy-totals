# Child care subsidy totals

We compare PolicyEngine US's 2026 state child care subsidy totals with what each state spent from the Child Care and Development Fund (CCDF) in fiscal year 2024. [`REPORT.md`](REPORT.md) gives the findings.

## Contents

| Path | What it holds |
|---|---|
| `REPORT.md` | The comparison and what drives each gap |
| `results/state_mechanisms.csv` and `.md` | One row per state: the model's totals under each scenario, ACF's spending and caseloads, and the records and units the model pays |
| `results/scenarios/` | National and state outputs of the five scenarios |
| `results/unpaid_eligible_bills/` | Reported bills and family fees of eligible families that six states' programs don't pay |
| `results/ga_priority_groups.json` | Georgia families with a bill that each eligibility test keeps |
| `results/bill_split_by_age.json` | Where the dataset's child care spending lands by child age |
| `results/teen_share_sweep.json` | Each program's payment with and without a 15-year-old's child care charge |
| `results/open_pull_requests/` | Runs of pull requests in review and, for two of them, of the `main` commits they branch from |
| `results/vermont/` | Vermont cases with two children |
| `data/acf/` | The three ACF tables the comparison reads |
| `scripts/` | The scripts that produce every file above |
| `sources.md` | Each source's address, retrieval date and SHA-256 hash, and the model commits and dataset revision |

## Set up

Each result file names the PolicyEngine US commit that produced it. Check out that commit and install its locked dependencies, then point `PYTHONPATH` at the checkout:

```bash
git clone https://github.com/PolicyEngine/policyengine-us ../policyengine-us
git -C ../policyengine-us fetch origin pull/10720/head
git -C ../policyengine-us checkout 194a498b97d6d30d8ccb310c89b8ba77f52d205b
uv sync --project ../policyengine-us --frozen
uv pip install --python ../policyengine-us/.venv/bin/python openpyxl
export PYTHONPATH=../policyengine-us
python=../policyengine-us/.venv/bin/python
```

`sources.md` gives the dataset's revision and hash. Download it once and name the file:

```bash
data=$(uvx --from huggingface_hub hf download --repo-type dataset \
  policyengine/populace-us populace_us_2024.h5 \
  --revision 9a814a3b3b53c0ecd6e1737b6ec862c31300ef6f)
```

## Run the scenarios

A run on the whole dataset can need more than 16 GB of memory, so `scripts/run_group.py` runs 24 groups of whole states at unchanged weights, and `scripts/merge_groups.py` adds them up. Each group needs about 2 GB of memory.

```bash
for g in $(seq 0 23); do
  $python scripts/run_group.py "$data" "$g" ../groups scripts/cc_gap.py 2026 \
    base ft_billed ft_all rate_billed rate_all
done
$python -I scripts/merge_groups.py ../groups results/scenarios
$python -I scripts/classify_states.py results/scenarios data/acf \
  results/state_mechanisms.csv results/state_mechanisms.md
```

`$python scripts/run_group.py "$data" -1 . x 2026` prints the states in each group by FIPS code.

## Run the other comparisons

`scripts/run_group.py` runs the other scripts too. It names each output after its scenario and group, so give each script a folder of its own:

```bash
for g in 7 13 17 18 20 21; do  # HI, NE, OK, NV, MT and ND
  $python scripts/run_group.py "$data" "$g" ../unpaid scripts/unpaid_eligible_bills.py 2026 ft_billed
done
$python scripts/run_group.py "$data" 14 ../georgia scripts/ga_priority_groups.py 2026 base
for g in $(seq 0 23); do
  $python scripts/run_group.py "$data" "$g" ../split scripts/bill_split_by_age.py 2026 base
done
$python -I scripts/merge_bill_split.py ../split results/bill_split_by_age.json
```

Two more scripts use synthetic families and need no dataset:

```bash
$python scripts/teen_share_sweep.py results/teen_share_sweep.json 2026
$python scripts/vt_multi_child_cases.py > results/vermont/two_child_cases.txt
```

To compare a pull request in review, check out each commit that `sources.md` lists for it. Then run `scripts/cc_gap.py` through `scripts/run_group.py` on group 11 for North Carolina or group 17 for Colorado.

`scripts/download_sources.sh` fetches ACF's two workbooks, checks their hashes and rebuilds `data/acf/`.

## Check the figures

`scripts/report_figures.py` computes the model and ACF figures in `REPORT.md` from the committed files, and the tests fail when the report lacks one of them. The scripts for the state table and the figures use only the Python standard library.

```bash
uv run --no-project --with pytest --with openpyxl python -m pytest -q
```
