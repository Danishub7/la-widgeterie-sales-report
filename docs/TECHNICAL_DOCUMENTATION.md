# Technical documentation — La Widgeterie

## 1. Scope and provenance

This project reproduces the four management analyses in *La Widgeterie Part B: From Reports to Decisions* (Savila Education, January 2025) using the five annual transaction workbooks and wholesaler master provided with the project.

The dataset contains 396,978 order lines across 60 monthly worksheets covering 2020–2024. The reference implementation describes the company and transaction set as a fictional/simulated teaching case. It is not live customer data or a client engagement.

The original Colab URL was supplied by the project owner. It was not readable in the current session, so this repository's notebook is the maintained reproducible version.

## 2. Input files and row grain

| Input | Worksheets / rows | Row grain |
|---|---:|---|
| supply_data_2020.xlsx | 12 monthly worksheets; 80,018 order lines | One SKU line in one wholesaler order |
| supply_data_2021.xlsx | 12 monthly worksheets; 79,130 order lines | One SKU line in one wholesaler order |
| supply_data_2022.xlsx | 12 monthly worksheets; 79,302 order lines | One SKU line in one wholesaler order |
| supply_data_2023.xlsx | 12 monthly worksheets; 78,949 order lines | One SKU line in one wholesaler order |
| supply_data_2024.xlsx | 12 monthly worksheets; 79,579 order lines | One SKU line in one wholesaler order |
| stores.xlsx | 275 records | One wholesaler |

**Total:** 396,978 order lines, 60 monthly tabs, 60,000 distinct order IDs and 275 wholesalers. An order ID can repeat across multiple order-line rows because one order can contain several parts.

## 3. Data dictionary

### ORDER_LINES — raw fields

| Field | Type | Description |
|---|---|---|
| Date | Date | Order date, 2020-01-01 through 2024-12-30 |
| Order_ID | String | Order identifier; repeated for multi-line orders |
| SKU_Name | String | Part code, with observed formatting variants |
| Quantity | Numeric | Units on the order line |
| Sales | Numeric / text placeholder / blank | Revenue for the order line, in euros |
| Location | String | Wholesaler name; joins to the master table |

### WHOLESALERS — master fields

| Field | Type | Description |
|---|---|---|
| location | String | Unique wholesaler join key |
| city | String | Wholesaler city |
| lat | Numeric | Latitude |
| lng | Numeric | Longitude |
| region | String | French region |

### Derived fields

| Field | Meaning |
|---|---|
| Year | Year from workbook name |
| Month | Month from worksheet name |
| Sales_imputed | True when missing sales were estimated |
| city, lat, lng, region | Wholesaler information added by the master-data join |

## 4. Data quality and issue log

| Field / issue | Count | Treatment |
|---|---:|---|
| Data split across five workbooks and 60 tabs | 396,978 order lines | Load all tabs and append Year / Month |
| Raw SKU labels / canonical SKU codes | 60 / 20 | Remove observed leading @ and trailing _fr; 11,835 rows standardized |
| Missing Sales values | 6,541 (1.65%) | Estimate using same-SKU, same-year average line price multiplied by quantity; flag the row |
| Estimated Sales value | €2,080,234 | Included in revenue totals; imputed row flag retained |
| Zero-quantity rows | 1,939 | Retain; do not include in the unit-price calculation |
| Wholesalers in master / distinct order locations | 275 / 275 | Many-to-one join; zero unmatched order locations |
| Distinct Order_ID values | 60,000 | Do not treat each order-line row as a distinct order |

### Missing-sales imputation

The source data contains text placeholders and blank/NA-formatted Sales cells. The 6,541 affected rows represent 1.65% of all order lines.

For each missing line:

1. Calculate observed unit price as Sales divided by Quantity for non-missing Sales lines with non-zero Quantity.
2. Group those line-level prices by Year and normalized SKU.
3. Calculate the arithmetic mean observed line price within each Year/SKU group.
4. Impute missing Sales as Quantity multiplied by the average unit price for that Year/SKU.
5. Set Sales_imputed = True.

All 6,541 missing Sales rows were imputed; the estimated revenue added is €2.08M. This is an explicit assumption, not invoice-level recovery. Review the imputed records separately when using the results operationally.

### SKU normalization

The observed values contain 60 distinct raw SKU spellings for 20 actual part codes. Standardization removes the leading @ and trailing _fr where present, then uppercases the result. This changes 11,835 rows. The normalization is deliberately narrow; do not add fuzzy mapping rules without inspecting the raw variants.

### Wholesaler master join

The master contains one row per wholesaler. Join order-line Location to master location, enforcing a many-to-one relationship. All 275 distinct order locations match the master. No order lines are dropped.

## 5. Business assumptions

These are case-provided rules, not statistical estimates from the transaction data.

| Input | Value | Decision |
|---|---:|---|
| Bonus plan start | January 2022 | 1 |
| Bonus plan annual cost | €250,000 | 1 |
| Renew condition | Average annual units must increase | 1 |
| Plant monthly capacity | 190,000 units | 2 |
| Inventory forecast | Average demand for each month over 2020–2024 | 2 |
| Contribution margin | 30% of sales for every part | 3 and 4 |
| SKU under review | SKU-9325 | 3 |
| Annual savings from retiring SKU-9325 | €150,000 | 3 |
| Wholesalers reporting they would move affected orders | Pichon, Bourgeois, De Sousa, Bruneau Coulon S.A. | 3 |
| Carpentier one-year failure probability | 25% | 4 |
| Payet agreement annual cost | €15,000 | 4 |
| Carpentier retention without / with agreement | 30% / 80% | 4 |

## 6. Calculations and verified findings

### Decision 1 — Sales bonus plan

Aggregate annual Quantity and Sales. Compare average annual units in 2020–2021 with 2022–2024. The renewal rule is based on units, not revenue.

| Year | Units | Revenue | Average revenue per unit |
|---|---:|---:|---:|
| 2020 | 2,096,207 | €23,807,082 | €11.36 |
| 2021 | 2,081,182 | €24,302,411 | €11.68 |
| 2022 | 2,070,976 | €24,957,792 | €12.05 |
| 2023 | 2,072,158 | €25,718,376 | €12.41 |
| 2024 | 2,080,969 | €26,668,930 | €12.82 |

- Average units before the plan: 2,088,694.5.
- Average units with the plan: 2,074,701.
- Change: −13,993.5 units/year (−0.67%).
- Revenue growth from 2020 to 2024: +12.02%.
- Average revenue per unit increased from €11.36 to €12.82 (+12.8% rounded).
- The plan cost €750,000 over 2022–2024.

**Decision under the case rule:** do not renew; average annual units did not increase. The before/after comparison is descriptive and cannot establish what volume would have been without the incentive plan.

### Decision 2 — Seasonal stock

Average demand by month is the total quantity sold in that month over five years divided by five. Required stock is calculated backward:

Opening stock required in month M = max(0, opening stock required next month + average demand in M − monthly capacity).

There is no stock requirement after December. This gives 119,833.8 units required on 1 November.

| Month | Average demand | Above capacity | Build units |
|---|---:|---:|---:|
| January | 166,763 | 0 | 0 |
| February | 167,868 | 0 | 0 |
| March | 167,580 | 0 | 0 |
| April | 169,509 | 0 | 0 |
| May | 168,924 | 0 | 0 |
| June | 135,590 | 0 | 0 |
| July | 134,167 | 0 | 19,897 |
| August | 132,009 | 0 | 57,991 |
| September | 169,223 | 0 | 20,777 |
| October | 168,831 | 0 | 21,169 |
| November | 251,480 | 61,480 | 0 |
| December | 248,354 | 58,354 | 0 |

The plant can start building as late as July. The build plan uses spare monthly capacity from October backward and targets 119,834 units on 1 November.

This rule assumes no starting stock, uses average monthly demand, and does not model product-specific constraints, lead times, service levels, or unobserved lost orders.

### Decision 3 — SKU-9325

For each year, identify orders from the four surveyed wholesalers that contain SKU-9325 by matching both wholesaler and Order_ID. The margin at risk is:

30% × (all company sales of SKU-9325 + other-part sales in those affected orders)

Compare this with €150,000 annual fixed-cost savings.

2024 detail:

| Wholesaler | Other-part sales in affected orders |
|---|---:|
| Pichon | €376,198 |
| De Sousa | €44,222 |
| Bruneau Coulon S.A. | €40,459 |
| Bourgeois | €38,205 |
| **Total** | **€499,084** |

- SKU-9325 company-wide 2024 sales: €374,379; margin at 30%: €112,314.
- Other-part sales in the four wholesalers' affected orders: €499,084; margin at 30%: €149,725.
- Total margin at risk: €262,039.
- Annual savings: €150,000.
- Net effect of retiring: −€112,039.
- The four wholesalers have 127 orders containing SKU-9325 in 2024; those orders total €512,362 in sales.
- The four wholesalers are 4/275 (1.45%) of the wholesaler count but account for 3.52% of 2024 company revenue.

The margin-at-risk calculation is larger than the savings. The decision remains to keep SKU-9325 in every year from 2020 through 2024:

| Year | SKU-9325 sales | Other parts in affected orders | Margin at risk | Net effect of retiring |
|---|---:|---:|---:|---:|
| 2020 | €347,425 | €511,195 | €257,586 | −€107,586 |
| 2021 | €356,131 | €463,312 | €245,833 | −€95,833 |
| 2022 | €363,545 | €473,404 | €251,085 | −€101,085 |
| 2023 | €366,587 | €443,453 | €243,012 | −€93,012 |
| 2024 | €374,379 | €499,084 | €262,039 | −€112,039 |

Break-even: retiring would only pay if less than approximately 25.2% of the other-part sales in affected orders were actually lost. The case rule assumes that all affected orders transfer to competitors.

### Decision 4 — Carpentier

Use 2024 as the latest complete year. Match Carpentier to the wholesaler master to identify the region, then calculate company, region and SKU concentration.

- Carpentier city: Dijon.
- Region: Bourgogne-Franche-Comté, with 11 wholesalers.
- Carpentier sales: €632,903.
- Share of company revenue: 2.37%.
- Share of regional revenue: 37.56%.
- More than 40% of regional sales in 7 of 20 SKUs.
- Highest regional SKU exposure: SKU-2972 at 45.6%.

Expected-value calculation:

Annual margin = Carpentier sales × 30% = €189,871.

Incremental margin saved if failure occurs = Annual margin × (80% − 30%) = €94,935.

Expected margin saved = 25% × €94,935 = €23,734.

Expected net benefit = €23,734 − €15,000 = €8,734.

Break-even failure probability = €15,000 / €94,935 = 15.8%.

**Decision under the case rule:** sign the agreement at a 25% failure probability, subject to confirming Payet can absorb the additional stock and customer volume.

## 7. Limitations and further checks

- Wholesaler orders are not end-customer sell-through. The data does not show consumer demand.
- When plant capacity is constrained, unfulfilled demand may not appear in Sales; actual peak requirements may be higher.
- There is no beginning inventory, on-hand stock, purchase cost, lead time, or part-level capacity data in the supplied workbook set.
- The bonus-plan before/after comparison is not a causal estimate.
- The 30% margin, €150,000 savings, failure probability, customer-retention rates, and survey answers are case assumptions.
- The SKU-9325 analysis assumes the four wholesalers move all orders containing the SKU. Actual responses may differ.
- Missing Sales imputation contributes approximately €2.08M of estimated revenue and should be disclosed in any decision pack.

## 8. Reproducibility

1. Put the five annual workbooks and stores.xlsx in data/raw/.
2. Install packages from requirements.txt.
3. Run notebooks/01_decision_analysis.ipynb from top to bottom.
4. Run pytest -q to check the decision functions.
5. Review the exported charts and report before distributing them.

## 9. Sources and rights

- Savila Education, *La Widgeterie Part B: From Reports to Decisions*, Luis Fernando Pérez Armas and Stephania Kossman, January 2025. The source brief contains an explicit restriction on copying and distribution; it is not stored in this repository.
- [Reference repository](https://github.com/alamgir773/widgeterie-sales-report), used as a comparison point for methodology and reported findings.

Raw transaction workbooks are excluded from version control by default. Confirm data ownership, case-material permissions and confidentiality before changing repository visibility.
