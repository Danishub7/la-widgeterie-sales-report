"""Load and prepare La Widgeterie order-line and wholesaler workbooks."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

TEXT_MISSING_MARKERS = {"missing", "manquante", "na", "n/a", "no", "-", "_", ""}
REQUIRED_ORDER_COLUMNS = {"Date", "Order_ID", "SKU_Name", "Quantity", "Sales", "Location"}
REQUIRED_WHOLESALER_COLUMNS = {"location", "city", "region"}


def _normalize_sku(value: object) -> object:
    if pd.isna(value):
        return value
    sku = str(value).strip()
    sku = re.sub(r"^@", "", sku)
    sku = re.sub(r"_fr$", "", sku, flags=re.IGNORECASE)
    return sku.upper()


def _month_from_sheet(sheet_name: str, fallback: pd.Series) -> pd.Series:
    match = re.search(r"(\d{1,2})$", str(sheet_name))
    if match:
        month = int(match.group(1))
        if 1 <= month <= 12:
            return pd.Series(month, index=fallback.index, dtype="int64")
    return fallback.dt.month


def load_order_lines(
    raw_dir: Path,
    years: Iterable[int],
    filename_pattern: str = "supply_data_{year}.xlsx",
) -> pd.DataFrame:
    """Read all monthly sheets and return a single, normalized order-line table."""
    frames: list[pd.DataFrame] = []
    for year in years:
        path = Path(raw_dir) / filename_pattern.format(year=year)
        if not path.exists():
            raise FileNotFoundError(f"Required source workbook not found: {path}")
        sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")
        for sheet_name, frame in sheets.items():
            frame = frame.copy()
            frame.columns = [str(c).strip() for c in frame.columns]
            missing = REQUIRED_ORDER_COLUMNS - set(frame.columns)
            if missing:
                raise ValueError(f"{path.name}/{sheet_name} is missing columns: {sorted(missing)}")
            frame["Year"] = int(year)
            frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
            frame["Month"] = _month_from_sheet(sheet_name, frame["Date"])
            frames.append(frame)

    if not frames:
        raise ValueError("No monthly worksheets were loaded.")

    orders = pd.concat(frames, ignore_index=True)
    orders["Order_ID"] = orders["Order_ID"].astype("string").str.strip()
    orders["SKU_Name"] = orders["SKU_Name"].map(_normalize_sku).astype("string")
    orders["Location"] = orders["Location"].astype("string").str.strip()
    orders["Quantity"] = pd.to_numeric(orders["Quantity"], errors="coerce")

    sales_text = orders["Sales"].astype("string").str.strip()
    sales_text = sales_text.mask(sales_text.str.lower().isin(TEXT_MISSING_MARKERS))
    orders["Sales"] = pd.to_numeric(sales_text, errors="coerce")
    orders["Sales_imputed"] = False

    # Estimate missing sales from same-SKU, same-year observed unit price.
    observed = orders[orders["Sales"].notna() & orders["Quantity"].notna() & orders["Quantity"].ne(0)].copy()
    observed["unit_price"] = observed["Sales"] / observed["Quantity"]
    price_lookup = observed.groupby(["Year", "SKU_Name"])["unit_price"].mean()
    missing_sales = orders["Sales"].isna() & orders["Quantity"].notna()
    for idx in orders.index[missing_sales]:
        key = (orders.at[idx, "Year"], orders.at[idx, "SKU_Name"])
        unit_price = price_lookup.get(key, np.nan)
        if pd.notna(unit_price):
            orders.at[idx, "Sales"] = float(orders.at[idx, "Quantity"]) * float(unit_price)
            orders.at[idx, "Sales_imputed"] = True

    return orders


def load_wholesalers(path: Path) -> pd.DataFrame:
    """Load wholesaler master and validate its join key."""
    wholesalers = pd.read_excel(path, engine="openpyxl")
    wholesalers.columns = [str(c).strip().lower() for c in wholesalers.columns]
    missing = REQUIRED_WHOLESALER_COLUMNS - set(wholesalers.columns)
    if missing:
        raise ValueError(f"Wholesaler master is missing columns: {sorted(missing)}")
    wholesalers["location"] = wholesalers["location"].astype("string").str.strip()
    if wholesalers["location"].duplicated().any():
        duplicates = wholesalers.loc[wholesalers["location"].duplicated(), "location"].tolist()
        raise ValueError(f"Duplicate wholesaler keys found: {duplicates[:10]}")
    return wholesalers


def prepare_analysis_table(
    raw_dir: Path,
    years: Iterable[int],
    year_file_pattern: str = "supply_data_{year}.xlsx",
    wholesaler_file: str = "stores.xlsx",
) -> pd.DataFrame:
    """Load orders, enrich with wholesaler fields, and enforce many-to-one join."""
    orders = load_order_lines(raw_dir, years, year_file_pattern)
    wholesalers = load_wholesalers(Path(raw_dir) / wholesaler_file)
    enriched = orders.merge(
        wholesalers,
        how="left",
        left_on="Location",
        right_on="location",
        validate="many_to_one",
        indicator=True,
    )
    unmatched = enriched["_merge"].ne("both")
    if unmatched.any():
        examples = enriched.loc[unmatched, "Location"].dropna().unique().tolist()[:10]
        raise ValueError(
            f"{int(unmatched.sum())} order lines do not match a wholesaler master row. "
            f"Example names: {examples}"
        )
    return enriched.drop(columns=["location", "_merge"])
