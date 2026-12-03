# Technical documentation

## 1. Scope

This project analyzes five years of wholesaler order-line data (2020–2024) to support four decisions described in *La Widgeterie Part B: From Reports to Decisions*. The notebook should be reproducible: the same source workbooks and configuration should produce the same cleaned table, metrics, charts, and written recommendations.

**Important:** the case brief is not the source dataset. The workbook names and schema below follow the public reference implementation and must be checked against the authorized files actually supplied before running the analysis.

## 2. Expected input files and grain

| File | Expected table | Row grain | Expected contents |
|---|---|---|---|
| `supply_data_2020.xlsx` … `supply_data_2024.xlsx` | `ORDER_LINES` | One part/SKU line in one wholesaler order | Monthly worksheets; transaction date, order ID, SKU, quantity, sales, wholesaler |
| `stores.xlsx` | `WHOLESALERS` | One wholesaler | Wholesaler name, city, coordinates, region |

An order may contain multiple lines. Therefore, `Order_ID` is not necessarily unique in the order-line table. The wholesaler master must have one row per wholesaler key before joining.

## 3. Data dictionary

### ORDER_LINES (expected raw fields)

| Field | Type | Meaning |
|---|---|---|
| `Date` | date | Order date |
| `Order_ID` | string | Order identifier; repeats across line items in one order |
| `SKU_Name` | string | Part code |
| `Quantity` | numeric | Units on the order line |
| `Sales` | numeric | Revenue for the order line, in euros |
| `Location` | string | Wholesaler name used to link to the master |

Derived fields:

| Field | Meaning |
|---|---|
| `Year`, `Month` | Calendar year and month derived from the date/workbook tab |
| `Sales_imputed` | Boolean flag identifying a sales value estimated during cleaning |
| `city`, `region`, `lat`, `lng` | Wholesaler attributes added from the master data |

### WHOLESALERS (expected fields)

| Field | Type | Meaning |
|---|---|---|
| `location` | string | Unique wholesaler key |
| `city` | string | City |
| `lat`, `lng` | numeric | Coordinates |
| `region` | string | Region |

## 4. Preparation and quality checks

1. Read each year's workbook and all monthly worksheets; attach year and month metadata.
2. Standardize column names and data types. Parse dates, quantities, and sales explicitly.
3. Convert textual missing-value markers in `Sales` to true nulls before numeric conversion.
4. Normalize SKU labels using a transparent, case-specific mapping. The reference implementation describes inconsistent prefixes/suffixes; verify actual variants before applying any normalization rule.
5. Estimate missing sales only under a documented rule. The reference implementation used each SKU's average observed unit price within the same year multiplied by line quantity, excluding zero-quantity rows from the price calculation. Keep an imputation flag and report the affected row count and euros.
6. Join the wholesaler table using the normalized wholesaler key. Enforce a many-to-one relationship and report unmatched rows; do not silently drop order lines.
7. Reconcile row counts, yearly revenue, units, unique order IDs, SKU count, and wholesaler count before analysis.

Do not treat zero quantity, missing sales, or unknown wholesaler mappings as interchangeable conditions. Investigate them separately and preserve source values where practical.

## 5. Business inputs (case assumptions)

The following are case-specified inputs, not estimates inferred from the transaction data. They are centralized in `src/config.py` so that a changed assumption updates the calculations consistently.

| Input | Default | Used for |
|---|---:|---|
| Bonus plan start year | 2022 | Decision 1 |
| Annual bonus plan cost | €250,000 | Decision 1 |
| Plant monthly capacity | 190,000 units | Decision 2 |
| Contribution margin rate | 30% of sales | Decisions 3 and 4 |
| SKU under review | SKU-9325 | Decision 3 |
| Annual savings from retiring SKU | €150,000 | Decision 3 |
| Wholesalers reporting they would move affected orders | Pichon, Bourgeois, De Sousa, Bruneau Coulon S.A. | Decision 3 |
| Carpentier one-year failure probability | 25% | Decision 4 |
| Payet agreement annual cost | €15,000 | Decision 4 |
| Carpentier business retained without / with agreement | 30% / 80% | Decision 4 |

## 6. Decision calculations

### Decision 1 — Sales bonus plan

- Aggregate annual units and revenue.
- Calculate mean annual units for the pre-plan period (2020–2021) and with-plan period (2022–2024).
- Calculate the percentage change in average annual units.
- Compare revenue and average selling price (revenue ÷ units) over time to explain whether revenue growth reflects volume, price, or both.
- Apply the COO's stated rule: renew only if average annual units increased after launch.

A before/after comparison is descriptive, not causal. It cannot isolate the bonus plan's effect from market demand, pricing, product mix, capacity constraints, or other changes.

### Decision 2 — Seasonal inventory build

- Calculate average units sold for each calendar month across the five years.
- Compare each month's average with the stated monthly capacity of 190,000 units.
- Work backward from December to calculate the inventory required at the start of each month to cover monthly demand in excess of capacity, never allowing required inventory below zero.
- Determine the stock required on 1 November.
- Work backward from October, using available pre-peak capacity (capacity minus forecast monthly demand) to accumulate that stock as late as possible. The latest month used in the build plan is the start month.

This is an average-month planning rule. It is sensitive to year-to-year variation and does not include starting stock, lead times, product-specific capacity, service-level targets, or actual lost orders unless those data are separately provided.

### Decision 3 — Retire SKU-9325

- Identify the four named wholesalers' orders in the selected analysis year that contain SKU-9325.
- Include every other line in those same orders, matched by order ID and wholesaler. Do not count unrelated orders from those wholesalers.
- Calculate margin at risk as:

  `margin_lost = margin_rate × (company_sales_of_SKU_9325 + other_part_sales_in_affected_orders)`

- Compare margin at risk with the annual €150,000 fixed-cost savings.
- Retire the SKU only when savings exceed the margin at risk, following the case rule.

The four wholesalers are identified by survey responses. The calculation assumes the stated behavior occurs; it does not prove that customers will switch all affected orders in practice. The selected year and any missing/imputed sales should be disclosed.

### Decision 4 — Carpentier credit risk

- Calculate Carpentier's share of total company revenue and share of revenue in its region.
- Calculate Carpentier's share of regional revenue by SKU to identify part-level concentration.
- Calculate Carpentier's annual margin: `margin_rate × Carpentier_sales`.
- Calculate the incremental margin retained if failure occurs: `annual_margin × (retention_with_agreement − retention_without_agreement)`.
- Calculate expected annual margin saved: `failure_probability × incremental_margin_retained`.
- Calculate expected net benefit: `expected_margin_saved − agreement_cost`.
- Calculate break-even failure probability: `agreement_cost ÷ incremental_margin_saved_if_failure`.

The failure probability and retention rates are business estimates. Test sensitivity to those assumptions and confirm Payet's ability to hold inventory and absorb the transferred customers before implementation.

## 7. Outputs

For each decision, the notebook should generate:

- one-sentence recommendation;
- two or three key metrics, with units and comparison periods;
- one chart with a readable title, axis labels, legend, and source note;
- relevant assumptions, uncertainty, and what the data cannot establish.

Charts should be exported to `images/` and the final management brief to `reports/`. Generated files should not be committed until they have been reviewed for accuracy and confidentiality.

## 8. Validation checklist

- [ ] Five annual workbooks and all expected monthly sheets were read.
- [ ] Raw row count reconciles to the concatenated table.
- [ ] Sales values are numeric; text placeholders and imputed values are separately counted.
- [ ] SKU normalization maps only verified variants to canonical SKU codes.
- [ ] Every order line maps to one wholesaler; unmatched rows are investigated.
- [ ] Wholesaler master key is unique and the join is many-to-one.
- [ ] Yearly revenue and units reconcile with trusted control totals, if available.
- [ ] Four decision calculations follow the case rules exactly.
- [ ] Charts use transparent axes and do not overstate small differences.
- [ ] The report distinguishes measured data from case assumptions and external benchmarks.

## 9. Sources and provenance

- Case brief: *La Widgeterie Part B: From Reports to Decisions*, Luis Fernando Pérez Armas and Stephania Kossman, Savila Education, January 2025 (provided separately by the user; copyright notice in the brief restricts reproduction/distribution).
- Reference implementation: [alamgir773/widgeterie-sales-report](https://github.com/alamgir773/widgeterie-sales-report). Its reported metrics are benchmarks only until independently rerun against the source workbooks.
