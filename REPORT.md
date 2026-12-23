# Child care subsidies in PolicyEngine US, 2026

We estimate $1.64 billion of state child care subsidies in 2026, using PolicyEngine US and its default dataset, Populace US 2024. The Administration for Children and Families (ACF) reports far more. In fiscal year 2024, the 50 states and DC spent $29.25 billion of federal and state money through the Child Care and Development Fund (CCDF), or $18.56 billion without the one-time supplemental funds of the American Rescue Plan Act (ARP). They spent $20.62 billion of the total on direct services. Our estimate falls short of that by $18.98 billion, or 92%.

Three features of the dataset account for much of the shortfall:

- Populace US 2024 records no hours or days of care. Without them, 28 of the 51 programs pay nothing, and with them each pays at least $1 million.
- It records what families say they paid for care. The subsidy formulas read that amount as the provider's full charge, and most programs pay no more than the charge.
- It marks no Georgia family as already enrolled, and Georgia takes new applicants only from priority groups.

In Connecticut and Colorado, our estimates exceed both ACF's figures and the states' own.

We ran PolicyEngine US 2.243.1 on December 23, 2026. ACF's figures cover fiscal year 2024, and its family counts are preliminary. [`sources.md`](sources.md) gives the exact commits and dataset revision.

## What holds each program down

PolicyEngine US models one child care subsidy program for each of the 50 states and DC. It works out subsidies for Supplemental Poverty Measure (SPM) units, which group people who live together and share resources.

We ran the model for 2026 on the dataset as shipped, and again after two changes to the inputs. First, we gave every child under 13 in a unit with a child care bill a full-time schedule: 8 hours a day, 5 days a week and 21 days a month. Then we also raised each of those bills to $1 million a year, so that a state with maximum rates pays those rates. We sort each program by the first run in which it pays a meaningful amount: $10,000 across the state on the dataset as shipped, or $1 million in the two later runs.

| Group | Programs | As shipped ($M) | Full-time schedule ($M) | Schedule and $1 million bill ($M) | ACF direct services ($M) | ACF total less ARP supplemental ($M) |
|---|---:|---:|---:|---:|---:|---:|
| Pays from the file | 16 | 1,643.6 | 2,200.6 | 38,890.0 | 4,755.6 | 3,903.9 |
| Needs a care schedule | 28 | 0.0 | 7,166.1 | 36,917.1 | 13,963.9 | 13,158.4 |
| Bills below family fees | 6 | 0.0 | 0.4 | 793.4 | 1,087.0 | 733.5 |
| Takes only priority groups | 1 | 0.0 | 0.0 | 0.0 | 816.2 | 767.0 |
| All | 51 | 1,643.6 | 9,367.2 | 76,600.5 | 20,622.8 | 18,562.7 |

Sixteen programs pay from the dataset as shipped. Twenty-eight need a care schedule, and with one they pay $7.17 billion. Six pay $526 in all as shipped, and $793.4 million once we raise families' bills. Only Georgia pays almost nothing in every run in the table.

Colorado accounts for $30.3 billion of the $1 million run, because the model doesn't yet cap its payments at county rates. With the caps we are adding in [PolicyEngine/policyengine-us#10723](https://github.com/PolicyEngine/policyengine-us/pull/10723), Colorado's total in that run falls to $720.3 million.

[`results/state_mechanisms.md`](results/state_mechanisms.md) gives every state's figures.

### Care schedules

The model's inputs for hours and days of care default to zero, and the dataset leaves them out. Microcosm builds the dataset, and we have drafted code for it that imputes days and hours of care for children aged 0 to 12 from the 2024 National Survey of Early Care and Education ([PolicyEngine/microcosm#916](https://github.com/PolicyEngine/microcosm/pull/916)).

### Reported bills

Microcosm takes each SPM unit's child care spending from the CPS ASEC, which asks what families paid for child care while they worked. The subsidy formulas read the answer as the provider's charge before any subsidy, and a family that reports no spending gets no subsidy on the dataset as shipped. Census Bureau staff matched the 2010 to 2014 surveys to CCDF records from 41 states and DC ([SEHSD Working Paper 2019-11](https://www.census.gov/library/working-papers/2019/demo/SEHSD-WP2019-11.html)). Of the households that received a subsidy, 57.6% reported no paid child care.

Some subsidized families may report only their copayment, and the model then computes the subsidy on a fraction of what the provider charged. In the same study, subsidized households reported an average of $952 a year in child care expenses, while CCDF records showed an average copayment of $625.

Most states pay the lesser of their rate and the provider's charge, so a family that reports a low bill gets a low subsidy. For example, with the full-time schedule, we estimate that Connecticut pays $860.1 million on reported bills and $1.39 billion on the $1 million bills.

### Family fees

Hawaii, Montana, Nebraska, Nevada, North Dakota and Oklahoma pay providers less a fee that the family owes. When a family reports a bill smaller than its fee, the state has nothing left to pay. In these six states, 49,586 of the 51,244 units that qualify and report a bill get no subsidy even with the full-time schedule. Every one of them reports a bill no larger than its fee, with an average bill of $942 a year against an average fee of $2,856.

### Georgia's priority groups

Georgia takes new applicants only from priority groups, such as families with very low incomes or a child with a disability, and exempts families already enrolled ([CAPS policy 7](https://caps.decal.ga.gov/assets/downloads/CAPS/07-CAPS_Policy-Priority%20Groups.pdf#page=1)). The dataset doesn't record enrollment, so the model treats every family as a new applicant. We estimate that 27,813 Georgia units with a bill meet the state's other tests in March 2026, but only two survey records among them belong to a priority group, and they carry almost no weight. Georgia's total comes to $39.

## Connecticut, Colorado and Vermont

Our estimate exceeds ACF's direct services in Connecticut by 86%, in Vermont by 48% and in Colorado by 21%. No other state's does. ACF counts only the spending and families that CCDF funds, so we also compare each state's own total.

| State | Our estimate ($M) | ACF direct services ($M) | State's own total ($M) | Units the model pays | Families CCDF funds in an average month |
|---|---:|---:|---:|---:|---:|
| Connecticut | 405.7 | 217.8 | 217.6 | 80,759 | 10,600 |
| Colorado | 203.7 | 167.7 | 162.1 | 18,806 | 11,600 |
| Vermont | 45.9 | 31.1 | 93.9 | 5,124 | 2,200 |

The totals from Connecticut and Colorado come close to ACF's. Connecticut spent $217.6 million on subsidies for an average of 15,575 families a month in state fiscal year 2024 ([Office of Early Childhood](https://www.ctoec.org/forms-documents/oec-at-a-glance-2024.pdf#page=2)), and Colorado appropriated $162.1 million for 2023-24 ([Joint Budget Committee staff](https://content.leg.colorado.gov/sites/default/files/fy2024-25_earbrf.pdf#page=10)).

Vermont pays for most of its program with other money. It spent $93.9 million in state fiscal year 2024 and $141.6 million in 2025 ([Department for Children and Families, slide 5](https://legislature.vermont.gov/Documents/2026/Workgroups/House%20Ways%20and%20Means/PreK/W~Janet%20McLaughlin~Use%20of%20Child%20Care%20Special%20Fund~2-5-2026.pdf#page=5)), so our estimate falls short of the full program.

In the model, a state never runs out of money. States can put eligible families on a waiting list when their CCDF funds run short ([GAO-19-222R](https://www.gao.gov/products/gao-19-222r)). In 11 of the 16 programs that pay on the dataset as shipped, including Connecticut's, the model pays every unit that qualifies in January and reports a bill. Across the 16, we estimate 314,078 paid units in 2026, while CCDF funded an average of 186,300 families a month. The model also pays each family less. We estimate an average of $5,024 a unit in Connecticut, where the state's own figures come to $13,971 a family.

Our estimates for these states rest on few survey records. The largest single record accounts for 75% of Colorado's total, 53% of Vermont's and 42% of Connecticut's.

Vermont pays providers its own rate whatever they charge ([Understanding Payments, question 3](https://outside.vermont.gov/dept/DCF/Shared%20Documents/CDD/CCFAP/CCFAP-Understanding-Payments.pdf#page=1)). Of the $45.9 million we estimate for Vermont, the model adds $29.8 million to household resources and leaves out the $16.2 million by which the state's payments exceed the bills that families report.

## State rules in review

We are reviewing three pull requests that add state rules to the model.

- **North Carolina's need for care.** The state pays only when parents need care for a reason it accepts, such as work or school. In [PolicyEngine/policyengine-us#10691](https://github.com/PolicyEngine/policyengine-us/pull/10691), we add that test, and we estimate that North Carolina's subsidies fall from $127.1 million to $2.0 million. Without the test, the model pays only four North Carolina records, and one of them accounts for 98% of the state's total.
- **Colorado's activity requirement.** Colorado also requires parents to work, study or take part in another eligible activity ([8 CCR 1403-1](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=31)). We add that test in [PolicyEngine/policyengine-us#10690](https://github.com/PolicyEngine/policyengine-us/pull/10690). On an earlier version of the model, we estimated that Colorado's subsidies fall from $270.7 million to $0.5 million with the test.
- **Colorado's county rates.** Colorado pays no more than its county's rate for each child's care. We add those rates in [PolicyEngine/policyengine-us#10723](https://github.com/PolicyEngine/policyengine-us/pull/10723). On the bills that families report, we still estimate a total of $203.7 million.

[`sources.md`](sources.md) lists the commits behind each comparison. North Carolina's comes from an older commit than the state table, which shows $127.7 million.

## What the dataset can't show

**Which children a bill covers.** The dataset holds one child care bill for each family, and the model splits it evenly among the family's members under 18. It assigns $12.7 billion of the $79.4 billion that families with children report to children aged 13 to 17. CCDF covers a child of that age only in limited cases, such as when the child can't care for themselves ([45 CFR 98.20](https://www.ecfr.gov/current/title-45/part-98/section-98.20)). In 24 states and DC, the model can pay toward a teenager's charge when a family enters a charge for each child, because it limits the payment by the family's whole bill ([PolicyEngine/policyengine-us#12816](https://github.com/PolicyEngine/policyengine-us/issues/12816)). For example, a Connecticut parent who earns $20,000 and pays $3,000 for a 3-year-old's full-time care gets $3,000. If the parent also pays $12,000 for a 15-year-old, the subsidy rises to $15,000.

**Family incomes.** States set income limits, so overstated income can cost a family its subsidy in the model. The dataset holds $321.9 billion of taxable withdrawals from SEP retirement accounts. Together with its IRA withdrawals, they come to 1.84 times the total that the IRS reports for the two in 2023 ([PolicyEngine/microcosm#2134](https://github.com/PolicyEngine/microcosm/issues/2134)). We haven't measured how many families with child care bills this affects.

[`README.md`](README.md) gives the commands that reproduce our estimates.
