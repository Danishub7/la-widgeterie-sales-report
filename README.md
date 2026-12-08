# La Widgeterie — From Reports to Decisions

**Python · pandas · NumPy · Matplotlib · Supply Chain Analytics · Decision Support**

[![Open notebook in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Danishub7/la-widgeterie-sales-report/blob/main/notebooks/01_decision_analysis.ipynb)

A reproducible case-study analysis that consolidates five years of wholesaler transactions and answers four management decisions: sales incentives, seasonal inventory, SKU portfolio rationalization, and customer credit-risk mitigation.

> **Case-study context:** La Widgeterie is a fictional industrial-parts business in a Savila Education teaching case. The transaction files are simulated case data, not live company records or a client engagement.

## Project at a glance

| Data scope | Verified count |
|---|---:|
| Annual workbooks / monthly tabs | 5 / 60 |
| Order lines | **396,978** |
| Unique orders | 60,000 |
| Wholesalers | 275 |
| Raw SKU spellings → normalized SKUs | 60 → 20 |
| SKU rows standardized | 11,835 |
| Missing sales values estimated | 6,541 (1.65%) |
| Estimated sales added | €2.08M |
| Date coverage | 1 Jan 2020 – 30 Dec 2024 |

The analysis joins order-line data to a wholesaler master table, normalizes product identifiers, documents the sales-imputation rule, and evaluates each decision using the business rule specified in the case.

## Executive summary

| Decision | Recommendation | Evidence |
|---|---|---|
| 1. Sales bonus plan | **Do not renew** | Average annual units fell from 2,088,695 before launch to 2,074,701 with the plan (−0.7%), while revenue rose 12.0% from 2020 to 2024 |
| 2. Seasonal production | **Start building in July** | Build 119,834 units by 1 November to cover average November–December demand above capacity |
| 3. SKU-9325 | **Keep the SKU** | €262,039 of margin is at risk versus €150,000 annual savings; retiring it has a net negative effect of €112,039 |
| 4. Carpentier | **Sign the Payet agreement** | Expected annual margin saved is €23,734; net benefit after the €15,000 fee is €8,734 at 25% failure probability |

## The four management decisions

### 1. Should La Widgeterie renew the sales bonus plan?

**Recommendation: Do not renew the €250,000 annual plan under the COO's unit-volume rule.**

| Metric | Before plan (2020–2021) | With plan (2022–2024) |
|---|---:|---:|
| Average annual units | 2,088,695 | 2,074,701 |
| Change |  | **−13,994 units (−0.7%)** |

Revenue increased from **€23.81M in 2020 to €26.67M in 2024 (+12.0%)**. Average revenue per unit increased from **€11.36 to €12.82 (+12.8%)**. The revenue increase therefore does not demonstrate a lift in unit volume. The plan cost €750,000 over its first three years.

![Annual units and revenue](images/decision-1-bonus-plan.svg)

### 2. When should the plant start building stock for the peak?

**Recommendation: Start the stock build in July and target 119,834 units in the warehouse on 1 November.**

The five-year average demand is 251,480 units in November and 248,354 in December, both above the plant's 190,000-unit monthly capacity.

| Build month | Units to build | Cumulative stock at month-end |
|---|---:|---:|
| July | 19,897 | 19,897 |
| August | 57,991 | 77,888 |
| September | 20,777 | 98,665 |
| October | 21,169 | **119,834** |

![Average monthly demand and stock build](images/decision-2-seasonal-stock.svg)

### 3. Should La Widgeterie retire SKU-9325?

**Recommendation: Keep SKU-9325.**

For 2024, the four surveyed wholesalers placed **127 orders containing SKU-9325**, with **€512,362** in total sales across those orders. The other parts in those orders represented €499,084 in sales.

| Margin component | Amount |
|---|---:|
| 30% margin on SKU-9325 sales (€374,379) | €112,314 |
| 30% margin on other parts in the affected orders (€499,084) | €149,725 |
| **Total margin at risk** | **€262,039** |
| Annual savings from retiring the SKU | €150,000 |
| **Net effect of retiring** | **−€112,039** |

The four wholesalers are only **4 of 275 (1.5%)** by count, but they represent **3.52% of 2024 company revenue**. Their size by count alone understates their commercial exposure. The keep decision is unchanged when the calculation is repeated for each year from 2020 through 2024.

![SKU-9325 margin at risk versus annual savings](images/decision-3-sku-9325.svg)

### 4. Should La Widgeterie sign the Carpentier continuity agreement?

**Recommendation: Sign the €15,000 annual agreement with Payet, subject to confirming Payet's capacity.**

Carpentier is based in Dijon. In 2024 it represented **2.37% of company revenue**, but **37.56% of sales in Bourgogne-Franche-Comté**, a region with 11 wholesalers. Carpentier accounted for more than 40% of regional sales in **7 of the 20 SKUs**; its regional share was highest for SKU-2972 at **45.6%**.

| Expected-value calculation | Amount |
|---|---:|
| Carpentier 2024 sales | €632,903 |
| Carpentier margin at 30% | €189,871 |
| Incremental margin retained if failure occurs (80% vs. 30%) | €94,935 |
| Expected margin saved at 25% failure probability | €23,734 |
| Less annual Payet agreement fee | €15,000 |
| **Expected net benefit** | **€8,734** |
| Break-even failure probability | **15.8%** |

![Carpentier share of regional SKU sales](images/decision-4-carpentier.svg)

## Data preparation and analytical workflow

1. **Consolidate:** combine 60 monthly worksheets from the five annual workbooks into one order-line dataset.
2. **Normalize SKUs:** remove the observed prefix/suffix inconsistencies and map 60 raw spellings to 20 canonical part codes.
3. **Handle missing sales:** 6,541 missing values (1.65% of order lines) are estimated as quantity multiplied by the average observed unit price for the same SKU and year. Each estimated row is flagged. Total estimated sales are approximately €2.08M.
4. **Enrich customers:** join the 275-row wholesaler master to order lines on wholesaler name. All 275 distinct order locations matched.
5. **Aggregate and filter:** calculate measures by year, month, SKU, order and wholesaler, following the rule for each decision.
6. **Visualize:** produce one manager-readable chart per decision and record the limitations alongside each recommendation.

## Repository structure

| Path | Purpose |
|---|---|
| notebooks/01_decision_analysis.ipynb | Reproducible end-to-end notebook |
| src/data_pipeline.py | Workbook ingestion, cleaning, sales imputation and wholesaler enrichment |
| src/analysis.py | Decision calculations and year-by-year SKU sensitivity |
| src/charts.py | Reusable Matplotlib charts |
| docs/TECHNICAL_DOCUMENTATION.md | Data dictionary, issue log, assumptions, formulas and limitations |
| docs/DECISION_REPORT_TEMPLATE.md | Management report structure |
| reports/management_decision_brief.md | Completed decision summary |
| images/ | Decision charts |
| tests/ | Unit tests for analytical functions |
| .github/workflows/python-tests.yml | Automated test workflow |

## Run the project

### 1. Install dependencies

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

### 2. Add the source workbooks

Place these six authorized files in data/raw/:

- supply_data_2020.xlsx
- supply_data_2021.xlsx
- supply_data_2022.xlsx
- supply_data_2023.xlsx
- supply_data_2024.xlsx
- stores.xlsx

The raw workbooks are excluded from Git by default. Do not commit them unless redistribution rights and confidentiality have been checked.

### 3. Run the notebook and tests

```bash
jupyter lab
pytest -q
```

Open notebooks/01_decision_analysis.ipynb and run all cells. The notebook can also be opened in Google Colab using the badge above once the repository is accessible to Colab.

## Notebook links

- [Original Google Colab notebook supplied for this project](https://colab.research.google.com/drive/1-rr4BXGpzrNEPSsG6TYQQGQQ6mJnTBJ3#scrollTo=KBv2yolzvIxm)
- [Notebook stored in this GitHub repository](notebooks/01_decision_analysis.ipynb)
- [Reference implementation](https://github.com/alamgir773/widgeterie-sales-report)

The original Colab link may require the owner's Google sharing permissions. Its contents were not independently accessible during this repository update; the notebook committed here is the maintained reproducible project notebook.

## Assumptions and limitations

- The case specifies a 30% margin rate for every part, monthly plant capacity of 190,000 units, €150,000 annual savings for retiring SKU-9325, and the Payet agreement's cost and customer-retention rates.
- The stock model uses average monthly demand over 2020–2024 and assumes no inventory is available before the build begins. Actual opening stock and weekly production constraints were not provided.
- Sales are wholesaler orders, not end-customer sell-through or unconstrained demand. Orders lost when capacity is full are not observed.
- The bonus-plan comparison is descriptive. It does not establish that the plan caused the change in unit sales.
- The SKU decision assumes the four named wholesalers move every order containing SKU-9325. Actual future customer behavior could differ.
- The Carpentier decision depends on the stated 25% failure probability and 30%/80% retention assumptions. Confirm Payet's ability to absorb the business before signing.

## Source and permissions

The case is *La Widgeterie Part B: From Reports to Decisions*, by Luis Fernando Pérez Armas and Stephania Kossman, Savila Education, January 2025. The case PDF includes an explicit restriction on copying and distribution; it is intentionally not included in this repository. Confirm rights before making course materials or source workbooks public.

---

**Project focus:** turning messy operational data into transparent, quantified decisions that a manager can act on.
