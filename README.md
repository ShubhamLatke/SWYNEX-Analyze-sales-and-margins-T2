# SWYNEX-Analyze-sales-and-margins-T2

Simulated retail profitability project for the **SWYNEX Data Analyst Internship (Curriculum V2 / Task 02)**. This repository contains the cleaned and formula-driven Excel analysis workbook, visual PDF report, populated validation evidence log, and reproducible methodology for analyzing sales, costs, gross profit, gross margins, and return rates across **January–May 2026**.

## Repository Deliverables

| File | Description |
| :--- | :--- |
| `SWYNEX-Analyze-sales-and-margins-Analysis-Workbook.xlsx` | 7-tab formula-driven workbook (`Executive_Summary`, `Month_Category_Analysis`, `Month_Region_Category`, `Cleaned_Transactions`, `Raw_Data`, `Validation_Evidence`, `Assumptions_&_Workflow`). |
| `SWYNEX-Analyze-sales-and-margins-Report.pdf` | Executive summary PDF report with embedded charts, Month × Category profitability table, key findings, and validation evidence. |
| `validation.csv` | Populated validation test log aligned with `validation-template.csv` (`T01`–`T03`). |
| `retail-sales-raw.csv` | Original supplied practice input (525 rows, 8 fields, unmodified). |
| `README.md` | Project overview, KPI definitions, workflow, findings, and reproducibility notes. |

## Headline KPIs (Valid Non-Returned Orders)

- **Raw Records:** 525 rows (25 exact duplicates removed → **500** unique rows)
- **Valid Transactions:** **483** rows (17 invalid rows excluded for `invalid-date` or missing `unit_price`)
- **Non-Returned Valid Orders (`returned = 0`):** **444** orders (**2,015** units sold)
- **Returned Valid Orders (`returned = 1`):** **39** orders (excluded from net sales/cost; included in return rate)
- **Overall Return Rate:** **8.07%** (`39 / 483`)
- **Total Net Sales:** **$699,180.00**
- **Total Cost:** **$454,517.12**
- **Total Gross Profit:** **$244,662.88**
- **Overall Gross Margin %:** **34.99%**

## Key Numerical Findings

1. **Home Leads Revenue, Profit & Margin:** `Home` generated **$190,450.00** in net sales (117 orders / 510 units) and **$68,606.18** in gross profit at a **36.02%** gross margin, with a relatively low **6.40%** return rate (`8/125`).
2. **March Revenue Peak vs. February Margin Peak:** Monthly net sales peaked in `2026-03` at **$150,400.00**, whereas gross margin peaked in `2026-02` at **37.13%** (`$51,457.25` gross profit) before dipping to **33.13%** in `2026-03` (`$49,831.21` gross profit) due to lower March margins in `Home` (**29.19%**) and `Office` (**30.36%**).
3. **Higher Return Concentration in Electronics & Accessories:** `Electronics` posted the highest category return rate at **10.08%** (`13/129`), followed by `Accessories` at **9.73%** (`11/113`), compared to `Home` (**6.40%**) and `Office` (**6.03%**).

## Original-to-Output Workflow

1. **Ingestion:** Loaded `retail-sales-raw.csv` (525 rows, 8 fields) into `Raw_Data` unchanged.
2. **Deduplication:** Removed 25 exact duplicate rows to create a 500-row working ledger in `Cleaned_Transactions`.
3. **Validation & Standardization:** Flagged 17 rows with unparseable dates (`invalid-date`) or null `unit_price` as `Excluded - Invalid`; normalized category/region casing to Title Case.
4. **KPI Formulas:**
   - `Net Sales = quantity * unit_price` (for valid rows where `returned = 0`)
   - `Cost = quantity * unit_cost` (for valid rows where `returned = 0`)
   - `Gross Profit = Net Sales - Cost`
   - `Gross Margin % = Gross Profit / Net Sales` (`N/A` if `Net Sales = 0`)
   - `Return Rate = Returned Valid Orders / Total Valid Orders`
5. **Aggregation:** Grouped by `Month × Category` and `Month × Region × Category` using dynamic Excel formulas.

## Validation Summary (`T01`–`T03`)

| test_id | test_case | pass_fail |
| :--- | :--- | :---: |
| `T01` | Normal input | **PASS** |
| `T02` | Missing or empty input | **PASS** |
| `T03` | Constraint violation | **PASS** |

See `validation.csv` for full expected vs. observed results and evidence.

## Assumptions & Limitations

- Returned orders (`returned = 1`) are excluded from net sales and cost per the KPI definitions, and included in transaction-level return rate calculations.
- Invalid rows with missing `unit_price` or unparseable dates are excluded rather than imputed.
- Dataset is a fictional 5-month retail practice 
