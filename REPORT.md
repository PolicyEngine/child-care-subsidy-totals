# Child care subsidies in PolicyEngine US, 2026

We estimate $1.78 billion of state child care subsidies in 2026, using PolicyEngine US and its default dataset, Populace US 2024. The Administration for Children and Families (ACF) reports far more. In fiscal year 2024, the 50 states and DC spent $29.25 billion of federal and state money through the Child Care and Development Fund (CCDF), or $18.56 billion without the one-time supplemental funds of the American Rescue Plan Act (ARP). They spent $20.62 billion of the total on direct services. Our estimate falls short of that by $18.84 billion, or 91%.

Three features of the dataset account for much of the shortfall:

- Populace US 2024 records no hours or days of care. Without them, 30 of the 51 programs pay nothing. With them, 27 of the 30 each pay at least $1 million.
- It records what families say they paid for care. The subsidy formulas read that amount as the provider's full charge, and most programs pay no more than the charge.
- It marks no Georgia family as already enrolled, and Georgia takes new applicants only from priority groups.

In Connecticut and Colorado, our estimates exceed both ACF's figures and the states' own.

We ran PolicyEngine US 2.299.11 on December 30, 2026. ACF's figures cover fiscal year 2024, and its family counts are preliminary. [`sources.md`](sources.md) gives the exact commits and dataset revision.

## What holds each program down

PolicyEngine US models child care subsidies in each of the 50 states and DC, and we count each state's subsidies as one program. It works out subsidies for Supplemental Poverty Measure (SPM) units, which group people who live together and share resources.

We ran the model for 2026 on the dataset as shipped, and again after two changes to the inputs. First, we gave every child under 13 in a unit with a child care bill a full-time schedule: 8 hours a day, 5 days a week and 21 days a month. Then we also raised each of those bills to $1 million a year, so that a state with maximum rates pays those rates. We sort each program by the first run in which it pays a meaningful amount: $10,000 across the state on the dataset as shipped, or $1 million in the two later runs.

| Group | Programs | As shipped ($M) | Full-time schedule ($M) | Schedule and $1 million bill ($M) | ACF direct services ($M) | ACF total less ARP supplemental ($M) |
|---|---:|---:|---:|---:|---:|---:|
| Pays from the file | 17 | 1,777.8 | 2,611.4 | 11,242.3 | 5,384.2 | 4,430.2 |
| Needs a care schedule | 27 | 0.0 | 8,232.3 | 35,654.9 | 13,335.4 | 12,632.1 |
| Bills below family fees | 6 | 0.0 | 0.4 | 788.2 | 1,087.0 | 733.5 |
| Takes only priority groups | 1 | 0.0 | 0.0 | 0.0 | 816.2 | 767.0 |
| All | 51 | 1,777.8 | 10,844.1 | 47,685.4 | 20,622.8 | 18,562.7 |

Seventeen programs pay from the dataset as shipped. Twenty-seven need a care schedule, and with one they pay $8.23 billion. Six pay $526 in all as shipped, and $788.2 million once we raise families' bills. Only Georgia pays almost nothing in every run in the table.

[`results/state_mechanisms.md`](results/state_mechanisms.md) gives every state's figures.

### Care schedules

The model's inputs for hours and days of care default to zero, and the dataset leaves them out. Microcosm builds the dataset, and we have drafted code for it that imputes days and hours of care for children aged 0 to 12 from the 2024 National Survey of Early Care and Education ([PolicyEngine/microcosm#916](https://github.com/PolicyEngine/microcosm/pull/916)).

Ohio's main program needs a schedule too. Ohio also pays a flat monthly voucher for families whose incomes exceed that program's limit, up to 200% of the federal poverty level ([Procedure Letter 36](https://dam.assets.ohio.gov/image/upload/childrenandyouth.ohio.gov/For%20Partners/Rules%20and%20Resources/2025/PL_36.pdf#page=2)). The voucher needs no schedule through October 2026, so we count Ohio among the programs that pay from the dataset as shipped. State law gives Ohio until November 1, 2026 to pay the voucher at its main program's rates, without that program's Step Up to Quality bonus ([Legislative Service Commission analysis of House Bill 96](https://www.lsc.ohio.gov/assets/legislation/136/hb96/en0/files/hb96-kid-bill-analysis-as-enacted-136th-general-assembly.pdf#page=10)). The model switches on that date. Those rates depend on hours of care, so the model pays no voucher on the dataset as shipped in November and December.

### Reported bills

Microcosm takes each SPM unit's child care spending from the CPS ASEC, which asks what families paid for child care while they worked. The subsidy formulas read the answer as the provider's charge before any subsidy, and a family that reports no spending gets no subsidy on the dataset as shipped. Census Bureau staff matched the 2010 to 2014 surveys to CCDF records from 41 states and DC ([SEHSD Working Paper 2019-11](https://www.census.gov/library/working-papers/2019/demo/SEHSD-WP2019-11.html)). Of the households that received a subsidy, 57.6% reported no paid child care.

Some subsidized families may report only their copayment, and the model then computes the subsidy on a fraction of what the provider charged. In the same study, subsidized households reported an average of $952 a year in child care expenses, while CCDF records showed an average copayment of $625.

Most states pay the lesser of their rate and the provider's charge, so a family that reports a low bill gets a low subsidy. For example, with the full-time schedule, we estimate that Connecticut pays $858.3 million on reported bills and $1.38 billion on the $1 million bills.

### Family fees

Hawaii, Montana, Nebraska, Nevada, North Dakota and Oklahoma pay providers less a fee that the family owes. When a family reports a bill smaller than its fee, the state has nothing left to pay. In these six states, 49,177 of the 50,835 units that qualify and report a bill get no subsidy even with the full-time schedule. Every one of them reports a bill no larger than its fee, with an average bill of $948 a year against an average fee of $2,806.

### Georgia's priority groups

Georgia takes new applicants only from priority groups, such as families with very low incomes or a child with a disability, and exempts families already enrolled ([CAPS policy 7](https://caps.decal.ga.gov/assets/downloads/CAPS/07-CAPS_Policy-Priority%20Groups.pdf#page=1)). The dataset doesn't record enrollment, so the model treats every family as a new applicant. We estimate that 27,813 Georgia units with a bill meet the state's other tests in March 2026, but only two survey records among them belong to a priority group, and they carry almost no weight. Georgia's total comes to $39.

## Connecticut, Colorado, Delaware and Vermont

Our estimate exceeds ACF's direct services in Connecticut by 85%, in Vermont by 48%, in Delaware by 31% and in Colorado by 21%. No other state's does. ACF counts only the spending and families that CCDF funds, so we also compare each state's own total where we found one.

| State | Our estimate ($M) | ACF direct services ($M) | State's own total ($M) | Units the model pays in 2026 | Families CCDF funds in an average month |
|---|---:|---:|---:|---:|---:|
| Connecticut | 402.1 | 217.8 | 217.6 | 80,759 | 10,600 |
| Colorado | 203.7 | 167.7 | 162.1 | 18,806 | 11,600 |
| Delaware | 120.5 | 92.3 | — | 13,241 | 3,800 |
| Vermont | 45.9 | 31.1 | 93.9 | 5,124 | 2,200 |

The totals from Connecticut and Colorado come close to ACF's. Connecticut spent $217.6 million on subsidies for 22,247 families in state fiscal year 2024, with an average of 15,575 in a month ([Office of Early Childhood](https://www.ctoec.org/forms-documents/oec-at-a-glance-2024.pdf#page=2)), and Colorado appropriated $162.1 million for 2023-24 ([Joint Budget Committee staff](https://content.leg.colorado.gov/sites/default/files/fy2024-25_earbrf.pdf#page=10)).

Vermont pays for most of its program with other money. It spent $93.9 million in state fiscal year 2024 and $141.6 million in 2025 ([Department for Children and Families, slide 5](https://legislature.vermont.gov/Documents/2026/Workgroups/House%20Ways%20and%20Means/PreK/W~Janet%20McLaughlin~Use%20of%20Child%20Care%20Special%20Fund~2-5-2026.pdf#page=5)), so our estimate falls short of the full program.

In the model, a state never runs out of money. States can put eligible families on a waiting list when their CCDF funds run short ([GAO-19-222R](https://www.gao.gov/products/gao-19-222r)). In 11 of the 17 programs that pay on the dataset as shipped, including Connecticut's, the number of units that the model pays during 2026 comes within 0.1% of the number that qualify in January and report a bill. Across the 17, we estimate 357,826 paid units in 2026, while CCDF funded an average of 212,400 families a month. Part of that gap comes from comparing a year's count with a monthly average. In Connecticut, where the state reports a count for the year, we estimate 80,759 paid units against its 22,247 families. The model also pays each family less there, an average of $4,979 a unit against the state's $9,781 a family.

Our estimates for these states rest on few survey records. The largest single record accounts for 75% of Colorado's total, 62% of Delaware's, 53% of Vermont's and 42% of Connecticut's.

Vermont and Delaware pay providers the state's rate whatever they charge ([Understanding Payments, question 3](https://outside.vermont.gov/dept/DCF/Shared%20Documents/CDD/CCFAP/CCFAP-Understanding-Payments.pdf#page=1); [Delaware's CCDF plan, section 4.3.4](https://mychildde.org/wp-content/uploads/4.15.26-ACF-118-CCDF-FFY-2025-2027-For-Delaware.pdf#page=59)). The model leaves the part of a payment above the family's bill out of household resources. That part comes to $84.7 million of Delaware's total and $16.2 million of Vermont's total.

Delaware began to pay that way in July 2024, so ACF's fiscal year 2024 covers only the first three months. The state's budget lists $65.9 million of General Fund spending on child care in state fiscal year 2024 ([Governor's recommended budget for 2026, page 49](https://budget.delaware.gov/budget/fy2026/documents/operating/dhss.pdf#page=49)) and has no line for the federal money that goes to child care, so we show no state total.

## Colorado's activity requirement

Colorado requires parents to work, study or take part in another eligible activity ([8 CCR 1403-1](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=31)). We are reviewing a pull request that adds that test to the model, [PolicyEngine/policyengine-us#10690](https://github.com/PolicyEngine/policyengine-us/pull/10690). We estimate that Colorado's subsidies fall from $203.7 million to $1,919 with the test. Three survey families carry almost all of Colorado's total, and each has two parents, one of whom reports no job, studies or disability. [`sources.md`](sources.md) lists the commits behind that comparison.

## What the dataset can't show

**Which children a bill covers.** The dataset holds one child care bill for each family, and the model splits it evenly among the family's members under 18. It assigns $12.7 billion of the $79.4 billion that families with children report to children aged 13 to 17. CCDF covers a child of that age only in limited cases, such as when the child can't care for themselves ([45 CFR 98.20](https://www.ecfr.gov/current/title-45/part-98/section-98.20)). In at least 16 states and DC, the model limits its payment by the family's whole bill, so it can pay toward a teenager's share ([PolicyEngine/policyengine-us#12816](https://github.com/PolicyEngine/policyengine-us/issues/12816)). For example, a New York parent who earns $20,000 and pays $3,000 for a 3-year-old's full-time care gets $3,000. If the parent also pays $12,000 for a 15-year-old, the subsidy rises to $15,000.

**Family incomes.** States set income limits, so overstated income can cost a family its subsidy in the model. The dataset holds $321.9 billion of taxable withdrawals from SEP retirement accounts. Together with its IRA withdrawals, they come to 1.84 times the total that the IRS reports for the two in 2023 ([PolicyEngine/microcosm#2134](https://github.com/PolicyEngine/microcosm/issues/2134)). We haven't measured how many families with child care bills this affects.

[`README.md`](README.md) gives the commands that reproduce our estimates.
