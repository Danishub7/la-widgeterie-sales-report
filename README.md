# La Widgeterie | Sales Analysis & Management Decisions

A reproducible Python/pandas project that turns five years of wholesaler order data (2020–2024) into four actionable management recommendations for La Widgeterie.

> **Project status: starter implementation.** The supplied Savila Education PDF is the case brief, not the underlying transaction dataset. The source Excel workbooks and wholesaler master file are not included. Results must be calculated from authorized input files before any recommendation is treated as verified.

## Business questions

1. **Sales incentives:** Did average annual units increase after the sales bonus plan began in 2022, and does the evidence support renewal?
2. **Seasonal production:** When should the plant begin building stock for the November–December peak, given monthly capacity of 190,000 units?
3. **SKU portfolio:** Does the €150,000 annual saving from retiring SKU-9325 exceed the contribution margin at risk from the part and the other lines in affected orders?
4. **Customer credit risk:** Is a €15,000 annual continuity agreement for Carpentier justified by the expected margin preserved if the wholesaler fails?

Each decision is designed to produce a one-sentence recommendation, two or three supporting metrics, one manager-readable chart, and material limitations.

## Repository map

| Path | Purpose |
|---|---|
| `notebooks/01_decision_analysis.ipynb` | End-to-end workflow and decision outputs |
| `src/data_pipeline.py` | Workbook ingestion, normalization, missing-sales treatment, wholesaler enrichment |
| `src/analysis.py` | Reusable calculations for all four decisions |
| `src/charts.py` | Four manager-readable visualizations |
| `src/config.py` | Case assumptions and source-file names |
| `docs/TECHNICAL_DOCUMENTATION.md` | Expected schema, transformations, formulas, validation, limitations |
| `docs/DECISION_REPORT_TEMPLATE.md` | Management-facing recommendation template |
| `data/raw/README.md` | Required input files and handling guidance |
| `tests/` | Unit tests for the calculation functions |

## Data inputs

Place authorized source files in `data/raw/` with these expected filenames:

- `supply_data_2020.xlsx` through `supply_data_2024.xlsx` (monthly worksheets)
- `stores.xlsx` (wholesaler master data)

The expected columns and data grain are documented in [Technical Documentation](docs/TECHNICAL_DOCUMENTATION.md). Verify the actual workbook schema before relying on the pipeline. Raw workbooks are excluded by `.gitignore`.

## Run locally

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab
```

Open `notebooks/01_decision_analysis.ipynb` and run all cells. Then run the unit tests:

```bash
pytest -q
```

The notebook expects the source files listed above. It cannot calculate actual findings until those files are provided.

## Decision rules

| Decision | Case rule |
|---|---|
| Bonus plan | Renew only if average annual units in 2022–2024 exceed the 2020–2021 average |
| Seasonal stock | Use the five-year average for each month and build stock as late as possible within 190,000 units/month capacity |
| SKU-9325 | Retire only if €150,000 savings exceed 30% margin on SKU-9325 sales plus other parts in affected orders |
| Carpentier | Sign only if probability-weighted incremental margin preserved exceeds the €15,000 annual agreement fee |

## Reference benchmark — not independently verified here

The [reference repository](https://github.com/alamgir773/widgeterie-sales-report) reports: do not renew the bonus plan; begin the stock build in July with 119,834 units required on 1 November; retain SKU-9325; and sign the Payet continuity agreement at the stated 25% failure probability, with a reported break-even probability of 15.8%.

These are reference-implementation outputs, not independently recalculated findings from source workbooks in this repository. Re-run the notebook against the authorized data before treating them as verified results.

## Analytical limitations

- Wholesaler orders are not the same as end-customer sell-through or unconstrained demand.
- The 30% margin, capacity, savings, failure probability, retention rates, and survey responses are case assumptions—not model estimates.
- A before/after comparison does not establish that the bonus plan caused a change in sales volume.
- Missing sales and SKU variants require transparent treatment and quality checks.
- The inventory plan is a simplified monthly capacity calculation; it does not optimize safety stock, lead times, or product-specific constraints.

## Source and permissions

Case: *La Widgeterie Part B: From Reports to Decisions*, Luis Fernando Pérez Armas and Stephania Kossman, Savila Education, January 2025. The supplied case brief carries a restriction on copying and distribution. This repository does not redistribute the PDF. Do not upload the case document or raw data unless you have the required rights and permissions. Review customer and commercial confidentiality before changing repository visibility.

## Suggested repository topics

`python` · `pandas` · `sales-analysis` · `business-analytics` · `supply-chain` · `inventory-planning` · `decision-analysis` · `data-cleaning`
