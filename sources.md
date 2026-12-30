# Sources

Where we list a SHA-256 hash, it identifies the copy we read. `scripts/download_sources.sh` checks the two ACF workbooks against these hashes before it extracts their tables.

## Spending and caseloads

- **CCDF Expenditures for FY 2024 (all appropriation years)**, Administration for Children and Families, Office of Child Care. Tables 3a and 4a give each state's federal and state spending and its spending of ARP supplemental funds.
  - Page: https://acf.gov/occ/data/fy-2024-ccdf-state-expenditure-data
  - File: https://acf.gov/sites/default/files/documents/occ/CCDF_Expenditures_for_FY_2024_all_appropriation_years.xlsx
  - Retrieved November 4, 2026
  - SHA-256: `a3ee490cbce4a54067f3f2da98ec622b0ad986422b7580b394a317004cc34b04`
  - Extracts: `data/acf/ccdf_table3a_fy2024.csv`, `data/acf/ccdf_table4a_fy2024.csv`
- **FY 2024 CCDF Data Tables (Preliminary)**, Administration for Children and Families, Office of Child Care. Table 1 gives the average monthly number of families and children in each state whose care CCDF funded.
  - Page: https://acf.gov/occ/data/fy-2024-ccdf-data-tables-preliminary
  - File: https://acf.gov/sites/default/files/documents/occ/FY2024-ccdf-data-tables-preliminary.xlsx
  - Retrieved November 4, 2026
  - SHA-256: `951479601b6ee67066352f06a0cc380e3200b4cb6700f6c207690e8174d2ac3f`
  - Extract: `data/acf/ccdf_fy2024_table1_children_served.csv`

- **OEC at a glance 2024**, Connecticut Office of Early Childhood, page 2.
  - File: https://www.ctoec.org/forms-documents/oec-at-a-glance-2024.pdf
  - Retrieved December 23, 2026
  - SHA-256: `7f9a337b120ae844b301de9bcb5222f9829b0df6c649d103d70ff2b48765396b`
- **Staff budget briefing, fiscal year 2024-25, Department of Early Childhood**, Colorado Joint Budget Committee, page 10.
  - File: https://content.leg.colorado.gov/sites/default/files/fy2024-25_earbrf.pdf
  - Retrieved December 23, 2026
  - SHA-256: `97dacfce074e94e80392f9d26cc9b28a8c0b714f8b3390e7b979a36eedfccbe1`
- **Use of Child Care Special Fund**, Vermont Department for Children and Families, February 5, 2026, slide 5.
  - File: https://legislature.vermont.gov/Documents/2026/Workgroups/House%20Ways%20and%20Means/PreK/W~Janet%20McLaughlin~Use%20of%20Child%20Care%20Special%20Fund~2-5-2026.pdf
  - Retrieved December 23, 2026
  - SHA-256: `6c4d9f56b089057c6b4028f5d4a4a2d40f83530c6d2b25aa6e19796dacfac99b`
- **Governor's Recommended Operating Budget, fiscal year 2026, Health and Social Services**, State of Delaware, page 49. The Child Care line gives General Fund spending in state fiscal year 2024.
  - File: https://budget.delaware.gov/budget/fy2026/documents/operating/dhss.pdf
  - Retrieved December 30, 2026
  - SHA-256: `0fd8bca71a2f619a112ebdfca1c40100b1bd962cfa011b6e811d83405f3dc2ff`

## Reported child care spending

- **Kathryn Shantz, "Using Administrative Records to Evaluate Child Care Expense Reporting among Child Care Subsidy Recipients"**, SEHSD Working Paper 2019-11, U.S. Census Bureau, presented at the Population Association of America's 2019 meeting. It matches CCDF administrative records to the 2010 to 2014 CPS ASEC.
  - Page: https://www.census.gov/library/working-papers/2019/demo/SEHSD-WP2019-11.html
  - File: https://www.census.gov/content/dam/Census/library/working-papers/2019/demo/sehsd-wp2019-11.pdf
  - Retrieved November 6, 2026
  - SHA-256: `224e41956bc09aff2d9d4be5eb98484ea9dc8d01ad67cab7adf9994077228dd3`
- **Microcosm's child care input**, which carries each SPM unit's child care spending from the CPS ASEC's `SPM_CHILDCAREXPNS`: https://github.com/PolicyEngine/microcosm/blob/main/packages/microcosm-build/src/microcosm/build/us_runtime/childcare.py

## Law and guidance

- **GAO-19-222R**, on waiting lists when CCDF funds run short: https://www.gao.gov/products/gao-19-222r
- **45 CFR 98.20**, a child's eligibility for CCDF services, as in force on November 1, 2026: https://www.ecfr.gov/current/title-45/part-98/section-98.20
- **Vermont Child Care Financial Assistance Program, "Understanding Payments"**, question 3, on paying the state rate whatever a provider charges.
  - File: https://outside.vermont.gov/dept/DCF/Shared%20Documents/CDD/CCFAP/CCFAP-Understanding-Payments.pdf#page=1
  - Retrieved November 4, 2026
  - SHA-256: `deffc72afe0f5cba1567504b231e0f5c4eeb02e5d155b526924db7197773dded`
- **Delaware CCDF Plan, federal fiscal years 2025 to 2027**, section 4.3.4(c) and (e), on paying the state rate whatever a provider charges.
  - File: https://mychildde.org/wp-content/uploads/4.15.26-ACF-118-CCDF-FFY-2025-2027-For-Delaware.pdf#page=59
  - Retrieved December 30, 2026
  - SHA-256: `a577901f73edd147cba316e178902ade1a7ee96c4954b4370cabf11bd3488485`
- **Delaware Division of Social Services, "Purchase of Care Billing Guidance for June 2024"**, on paying every provider the state rate from July 1, 2024: https://mychildde.org/purchase-of-care-billing-guidance-for-june-2024/
- **Ohio Department of Children and Youth, Procedure Letter 36**, October 29, 2025, on the Child Care Choice Voucher Program.
  - File: https://dam.assets.ohio.gov/image/upload/childrenandyouth.ohio.gov/For%20Partners/Rules%20and%20Resources/2025/PL_36.pdf
  - Retrieved December 30, 2026
  - SHA-256: `c4726615ce79f5687a2f42da1b865a8eb520f4be97724329722ace5151afc55f`
- **Ohio Legislative Service Commission, final analysis of House Bill 96 (136th General Assembly)**, section 423.190, on paying the voucher at the main program's rates, without the Step Up to Quality bonus, by November 1, 2026.
  - File: https://www.lsc.ohio.gov/assets/legislation/136/hb96/en0/files/hb96-kid-bill-analysis-as-enacted-136th-general-assembly.pdf#page=10
  - Retrieved December 30, 2026
  - SHA-256: `8fae3b08e8657e38ef4a4428574454306d2d4246a7ad8d04fe452682e35b00d6`
- **Colorado, 8 CCR 1403-1, section 3.111**, the Child Care Assistance Program's activity requirement: https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=31
- **Colorado, 8 CCR 1403-1, sections [3.125(FFF)](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=101), [3.128(T)](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=116) and [3.130](https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=12658&fileName=8%20CCR%201403-1#page=118)**, what a county pays a provider, what a provider may charge a family, and the county reimbursement rates and care units
- **Georgia Childcare and Parent Services, policy 7, "Priority Groups"**: https://caps.decal.ga.gov/assets/downloads/CAPS/07-CAPS_Policy-Priority%20Groups.pdf

PolicyEngine/policyengine-us#10690 cites the state law behind its change.

## Colorado's county reimbursement rates

- **CDEC, State-Established Daily Licensed Provider Reimbursement Rates**, effective [October 1, 2024](https://drive.google.com/file/d/1j9wqebwdFbZqNIpwuLcYEXgKqKvXagUf/view) and [October 1, 2025](https://drive.google.com/file/d/1wK5dCjkW_uqj06tTd0af9-fC6gAfGu5v/view).
- **CDEC, County CCCAP Policies and Rate Plans**, 158 county rate plans from the [current folder](https://drive.google.com/drive/folders/1YSLL5Sn32NyKbp8Z0063ldFbAhQwfHW_) and its historical subfolders.
- Retrieved November 8, 2026. `data/co_rates/sources.tsv` lists each file's Google Drive ID and SHA-256 hash, and `scripts/co_rates/download_co_rates.sh` checks each download against them.

## Model and data

- **PolicyEngine US** (https://github.com/PolicyEngine/policyengine-us), at these commits:
  - `9ef86e9dd8bf27e43fa2d5823c973d4a02496f8b`, version 2.299.11: every file in `results/` outside `results/open_pull_requests/` and `results/colorado/`
  - `1ff0e0e127ff650123f2b0b5d11cf6c95eee8c43` and `bf0e843d5325ff4ce691b04639603ee8e846ee43`: PolicyEngine/policyengine-us#10690, Colorado's activity requirement, before and after, on version 2.276.4
- **PolicyEngine Core** 3.63.0 for the runs at `9ef86e9dd8bf27e43fa2d5823c973d4a02496f8b`, and 3.49.41 for the PolicyEngine/policyengine-us#10690 runs
- **Populace US 2024**, the default dataset at those commits: `hf://datasets/policyengine/populace-us/populace_us_2024.h5@populace-us-2024-spm-20260909`
  - Revision: `9a814a3b3b53c0ecd6e1737b6ec862c31300ef6f`
  - Size: 826,917,837 bytes
  - SHA-256: `6496cc4393d4d3c6574f76eca231de5898c803b9067645591fd5c4d3e65aee84`

We ran the model on December 30, 2026, on GitHub's runners.
