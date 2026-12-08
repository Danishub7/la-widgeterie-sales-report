# Raw source workbooks

The analysis expects these authorized files in this folder:

- supply_data_2020.xlsx
- supply_data_2021.xlsx
- supply_data_2022.xlsx
- supply_data_2023.xlsx
- supply_data_2024.xlsx
- stores.xlsx

The workbooks are intentionally excluded from Git by the repository .gitignore. Add them locally only after confirming you have rights to use and store the files. Do not commit customer-level or course-material workbooks to a public repository without permission.

The pipeline combines 60 monthly tabs into one order-line table. See docs/TECHNICAL_DOCUMENTATION.md for the data dictionary, data-quality log, imputation rule and calculations.
