# Child care subsidies in PolicyEngine US, 2026

We estimate $1.64 billion of state child care subsidies in 2026, using PolicyEngine US and its default dataset, Populace US 2024. States spent far more. The Administration for Children and Families (ACF) reports that the 50 states and DC spent $29.25 billion of federal and state Child Care and Development Fund (CCDF) money in fiscal year 2024, or $18.56 billion without the one-time supplemental funds of the American Rescue Plan Act (ARP). They spent $20.62 billion of the total on direct services. Our estimate falls short of that by $18.98 billion, or 92%.

Three features of the dataset hold our total down:

- Populace US 2024 records no hours or days of care, and 28 of the 51 programs pay nothing without them.
- It records what families say they paid for care. The model reads that amount as the provider's full bill, and most programs pay no more than the bill.
- It marks no Georgia family as already enrolled, and Georgia takes new applicants only from priority groups.

In three states (Connecticut, Colorado and Vermont), our estimates exceed what ACF reports.

## What holds each program down

PolicyEngine US models one child care subsidy program for each of the 50 states and DC. We ran the model for 2026 on the dataset as shipped, and again after two changes to the inputs. The model works with Supplemental Poverty Measure (SPM) units, which group people who live together and share resources. First, we gave every child under 13 in a unit with a child care bill a full-time schedule: 8 hours a day, 5 days a week and 21 days a month. Then we also raised each of those bills to $1 million a year, so that the states' own rates set the payments. We sort the programs by the first run in which they pay.

| Group | Programs | As shipped ($M) | Full-time schedule ($M) | Schedule and $1 million bill ($M) | ACF direct services ($M) | ACF total less ARP supplemental ($M) |
|---|---:|---:|---:|---:|---:|---:|
| Pays from the file | 16 | 1,643.6 | 2,200.6 | 38,890.0 | 4,755.6 | 3,903.9 |
| Needs a care schedule | 28 | 0.0 | 7,166.1 | 36,917.1 | 13,963.9 | 13,158.4 |
| Bills below family fees | 6 | 0.0 | 0.4 | 793.4 | 1,087.0 | 733.5 |
| Takes only priority groups | 1 | 0.0 | 0.0 | 0.0 | 816.2 | 767.0 |
| All | 51 | 1,643.6 | 9,367.2 | 76,600.5 | 20,622.8 | 18,562.7 |

Sixteen programs pay from the dataset as shipped. Twenty-eight need a care schedule, and with one they pay $7.17 billion. Six pay $526 in all as shipped, and $793.4 million once we raise families' bills. Only Georgia pays almost nothing in every run in the table.

[`results/state_mechanisms.md`](results/state_mechanisms.md) gives every state's figures. [`results/scenarios/`](results/scenarios/) also holds two wider runs, in which every child under 13 has the schedule and then every family with such a child has the $1 million bill.

### Care schedules

The model's inputs for hours and days of care default to zero, and the dataset leaves them out. Microcosm builds the dataset, and we have drafted code for it that imputes days and hours of care for children aged 0 to 12 from the 2024 National Survey of Early Care and Education ([PolicyEngine/microcosm#916](https://github.com/PolicyEngine/microcosm/pull/916)).

### Reported bills

Microcosm takes each SPM unit's child care spending from the CPS ASEC, which asks what families paid for child care while they worked. The model reads the answer as the family's bill before any subsidy. Census Bureau staff matched the survey to CCDF records for 2010 to 2014 ([SEHSD Working Paper 2019-11](https://www.census.gov/library/working-papers/2019/demo/SEHSD-WP2019-11.html)). Of the households that received a subsidy, 57.6% reported no paid child care.

Most states pay the lesser of their rate and the provider's charge, so a family that reports a low bill gets a low subsidy. For example, we estimate that Connecticut pays $405.7 million on the dataset as shipped, $860.1 million with the full-time schedule and $1.39 billion with the $1 million bill.

### Family fees

Hawaii, Montana, Nebraska, Nevada, North Dakota and Oklahoma pay providers less a fee that the family owes. When a family reports a bill smaller than its fee, the state has nothing left to pay. In these six states, UNPAID units that qualify and report a bill get no subsidy even with the full-time schedule, and every one of them reports a bill no larger than its fee. They report an average of BILL and owe FEE.

### Georgia's priority groups

Georgia takes new applicants only from priority groups, such as families with very low incomes or a child with a disability, and exempts families already enrolled ([CAPS policy 7](https://caps.decal.ga.gov/assets/downloads/CAPS/07-CAPS_Policy-Priority%20Groups.pdf#page=1)). The dataset doesn't record enrollment, so the model treats every family as a new applicant. We estimate that 27,813 Georgia units with a bill meet the state's other tests in March 2026, but only two survey records among them belong to a priority group, and they carry almost no weight. Georgia's total comes to $39.

## Three states where our estimate exceeds ACF's

Our estimate exceeds ACF's direct services in Connecticut by 86%, in Vermont by 48% and in Colorado by 21%. In each state, the model pays more families than the state served in an average month of fiscal year 2024.

| State | Our estimate ($M) | ACF direct services ($M) | Units the model pays | Families served in an average month |
|---|---:|---:|---:|---:|
| Connecticut | 405.7 | 217.8 | 80,759 | 10,600 |
| Colorado | 203.7 | 167.7 | 18,806 | 11,600 |
| Vermont | 45.9 | 31.1 | 5,124 | 2,200 |

The model pays any family that qualifies and reports a bill, while states serve as many families as their funds allow. In 11 of the 16 programs that pay on the dataset as shipped, the model pays every unit that qualifies in January and reports a bill. Across the 16, we estimate 314,078 paid units in 2026, against an average of 186,300 families a month in ACF's figures. The model also pays each family less. We estimate an average of $5,024 a unit in Connecticut, where ACF's figures come to $20,550 of direct services per family.

Vermont pays providers its own rate whatever they charge ([Understanding Payments, question 3](https://outside.vermont.gov/dept/DCF/Shared%20Documents/CDD/CCFAP/CCFAP-Understanding-Payments.pdf#page=1)). Of the $45.9 million we estimate for Vermont, $16.2 million exceeds the bills that the paid families report. The model counts the other $29.8 million in household benefits.

These totals rest on few survey records. The largest single record accounts for 75% of Colorado's total, 53% of Vermont's and 42% of Connecticut's.

## State rules in review

We are reviewing three pull requests that add state rules to the model.

- **North Carolina's need for care.** The state pays only when parents need care for a reason it accepts, such as work or school. [PolicyEngine/policyengine-us#10691](https://github.com/PolicyEngine/policyengine-us/pull/10691) adds that test, and we estimate that North Carolina's subsidies then fall from $127.1 million to $2.0 million. Without the test, the model pays only four North Carolina records, and one of them accounts for 98% of the state's total.
- **Colorado's activity requirement.** Colorado also requires parents to work, study or take part in another eligible activity ([8 CCR 1403-1](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=31)). [PolicyEngine/policyengine-us#10690](https://github.com/PolicyEngine/policyengine-us/pull/10690) adds that test. We haven't estimated its effect.
- **Colorado's county rates.** [PolicyEngine/policyengine-us#10723](https://github.com/PolicyEngine/policyengine-us/pull/10723) adds each county's rates and has the model cap Colorado's payments at them. With the caps, we still estimate $203.7 million for Colorado.

## What the dataset can't show

**Which children a bill covers.** The dataset holds one child care bill for each family, and the model splits it evenly among the members it pays for. The model assigns TEEN of the CHILD that families with children report to children aged 13 to 17. CCDF covers a child of that age only in limited cases, such as when the child can't care for themselves ([45 CFR 98.20](https://www.ecfr.gov/current/title-45/part-98/section-98.20)).

**Copayments.** A family with a subsidy may report only its copayment. The model reads that copayment as the whole bill and pays a second subsidy against it.

**Family incomes.** States set income limits, and the dataset overstates some families' incomes. For example, it holds $321.9 billion of taxable withdrawals from SEP retirement accounts, while a build from November 27 holds $2.4 billion ([PolicyEngine/microcosm#2134](https://github.com/PolicyEngine/microcosm/issues/2134)).

We date ACF's figures to the tables we downloaded on November 4, 2026. [`README.md`](README.md) gives the commands behind every figure, and [`sources.md`](sources.md) lists each source with its hash.
