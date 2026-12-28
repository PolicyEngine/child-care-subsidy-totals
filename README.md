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
| `results/teen_share_sweep.json` | Each program's payment with and without a 15-year-old's child care charge, in three cases |
| `results/open_pull_requests/` | Runs of the dataset as shipped, before and after each pull request in review |
| `results/vermont/` | Vermont cases with two children |
| `results/colorado/co_rates_parsed.json` | Colorado's child care reimbursement rates, parsed from the state's tables and the county rate plans |
| `data/acf/` | The three ACF tables the comparison reads |
| `data/co_rates/sources.tsv` | The Google Drive ID and SHA-256 hash of each Colorado rate source |
| `scripts/` | The scripts that produce every file above |
| `sources.md` | Each source's address, with a retrieval date and SHA-256 hash for the documents behind our figures, and the model commits and dataset revision |

## Set up

Each result file names the PolicyEngine US commit that produced it. Check out that commit and install its locked dependencies, then point `PYTHONPATH` at the checkout:

```bash
git clone https://github.com/PolicyEngine/policyengine-us ../policyengine-us
git -C ../policyengine-us checkout 72aca2c86c4cbddc47d2546367c07059777b67b8
uv sync --project ../policyengine-us --frozen
uv pip install --python ../policyengine-us/.venv/bin/python openpyxl
export PYTHONPATH=../policyengine-us
python=../policyengine-us/.venv/bin/python
```

`sources.md` gives the dataset's revision and hash. Download it once and name the file:

```bash
data=$(uvx --from huggingface_hub hf download -q --repo-type dataset \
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
for pair in 7:HI 13:NE 17:OK 18:NV 20:MT 21:ND; do
  g=${pair%%:*}
  $python scripts/run_group.py "$data" "$g" ../unpaid scripts/unpaid_eligible_bills.py 2026 ft_billed
  cp "../unpaid/ft_billed-g$(printf %02d "$g").json" "results/unpaid_eligible_bills/${pair##*:}.json"
done
$python scripts/run_group.py "$data" 14 ../georgia scripts/ga_priority_groups.py 2026 base
cp ../georgia/base-g14.json results/ga_priority_groups.json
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

To compare a pull request in review, fetch it and check out each commit that `sources.md` lists for it. Install the PolicyEngine Core version that `sources.md` gives for the run, then run `scripts/cc_gap.py` on the group that holds the state, which is 11 for North Carolina and 17 for Colorado:

```bash
git -C ../policyengine-us fetch origin pull/10691/head
git -C ../policyengine-us checkout 1807b1d5ccf50f1827b15eec84f6ed82b0048ae7
$python scripts/run_group.py "$data" 11 ../10691-head scripts/cc_gap.py 2026 base
cp ../10691-head/base-g11.json results/open_pull_requests/10691-head.json
```

In `results/open_pull_requests/`, names ending in `-base` hold the run before the pull request, and names ending in `-head` hold the run after it. The PolicyEngine/policyengine-us#10690 runs cover every state.

`scripts/download_sources.sh` fetches ACF's two workbooks, checks their hashes and rebuilds `data/acf/`.

## Run everything on GitHub

The [State totals workflow](.github/workflows/state-totals.yml) runs the scenarios and the other comparisons above on GitHub's runners, except the pull requests in review. It takes the full SHA of a PolicyEngine US commit and reads the ACF tables in `data/acf/`. A run took about six minutes on December 28, 2026.

```bash
gh workflow run state-totals.yml -f commit=72aca2c86c4cbddc47d2546367c07059777b67b8
```

The run saves its files as the `results` artifact, laid out like `results/`. `scripts/collect_results.py` stops the run if a file is missing or comes from another commit. Replace the committed files with them, giving the run's ID:

```bash
new=$(mktemp -d) &&
  gh run download <run ID> -n results -D "$new" &&
  cp -R "$new"/. results/
```

## Check Colorado's county rates

PolicyEngine US caps Colorado's payment for each child at the county's rate ([PolicyEngine/policyengine-us#10723](https://github.com/PolicyEngine/policyengine-us/pull/10723)). We took the rates from two state tables and 158 county rate plans that Colorado's Department of Early Childhood (CDEC) publishes.

- `scripts/co_rates/download_co_rates.sh` downloads the files that `data/co_rates/sources.tsv` lists, checks their hashes and writes a text copy of each. It needs `curl` and `pdftotext`.
- `scripts/co_rates/parse_co_rates.py` reads those copies into `results/colorado/co_rates_parsed.json`. It stops with an error if a listed plan is missing. It also stops if a plan that took effect on or after October 1, 2024 lists a regular licensed rate that differs from the state's table. In every plan, it checks that the county set its regular part-time rate at 55% of the full-time rate, full-time plus part-time at 155%, and two full-time units at 200%.
- `scripts/co_rates/gen_co_rate_params.py` writes PolicyEngine US's three rate files from the parsed rates.

To check the rate files, check out the commit, write the files again and ask Git what changed:

```bash
git -C ../policyengine-us checkout 72aca2c86c4cbddc47d2546367c07059777b67b8
scripts/co_rates/download_co_rates.sh ../co-rates &&
  $python -I scripts/co_rates/parse_co_rates.py ../co-rates results/colorado/co_rates_parsed.json &&
  $python -I scripts/co_rates/gen_co_rate_params.py results/colorado/co_rates_parsed.json ../policyengine-us &&
  git -C ../policyengine-us add --intent-to-add policyengine_us/parameters/gov/states/co/ccap/rates &&
  git -C ../policyengine-us diff --exit-code && echo "The rate files match"
```

## Check the figures

`scripts/report_figures.py` computes the model and ACF figures in `REPORT.md` from the committed files, and the tests fail when the report lacks one of them. The scripts for the state table and the figures use only the Python standard library.

```bash
uv run --no-project --with pytest --with openpyxl --with pyyaml \
  --with pandas==3.0.0 --with tables==3.11.1 python -m pytest -q
```
