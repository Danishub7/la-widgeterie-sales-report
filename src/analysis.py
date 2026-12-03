"""Decision calculations. Functions accept the normalized order-line DataFrame."""
from __future__ import annotations

import pandas as pd


def _require(df: pd.DataFrame, columns: set[str]) -> None:
    missing = columns - set(df.columns)
    if missing:
        raise ValueError(f"Analysis table is missing columns: {sorted(missing)}")


def decision_1_bonus_plan(
    df: pd.DataFrame, start_year: int = 2022
) -> dict[str, object]:
    _require(df, {"Year", "Quantity", "Sales"})
    yearly = (
        df.groupby("Year", as_index=False)
        .agg(units=("Quantity", "sum"), revenue=("Sales", "sum"))
        .sort_values("Year")
    )
    yearly["average_price_per_unit"] = yearly["revenue"] / yearly["units"].where(yearly["units"].ne(0))
    before = yearly.loc[yearly["Year"] < start_year, "units"].mean()
    after = yearly.loc[yearly["Year"] >= start_year, "units"].mean()
    if pd.isna(before) or pd.isna(after) or before == 0:
        raise ValueError("Insufficient annual unit data before or after the bonus plan start year.")
    change_pct = (after / before - 1) * 100
    return {
        "yearly": yearly,
        "average_units_before": float(before),
        "average_units_after": float(after),
        "units_change_pct": float(change_pct),
        "renew_under_case_rule": bool(after > before),
    }


def decision_2_stock_build(
    df: pd.DataFrame, capacity: float = 190_000
) -> dict[str, object]:
    _require(df, {"Year", "Month", "Quantity"})
    monthly = df.groupby("Month")["Quantity"].sum().reindex(range(1, 13), fill_value=0) / df["Year"].nunique()
    monthly.name = "average_units"

    # Inventory required on the first of each month, working backward from December.
    stock_needed: dict[int, float] = {}
    required_next_month = 0.0
    for month in range(12, 0, -1):
        required = max(0.0, required_next_month + float(monthly.loc[month]) - capacity)
        stock_needed[month] = required
        required_next_month = required

    target_stock_nov_1 = stock_needed[11]
    remaining = target_stock_nov_1
    build_rows: list[dict[str, float | int]] = []
    # Allocate available surplus capacity from October backward, so production is as late as possible.
    for month in range(10, 0, -1):
        if remaining <= 0:
            break
        spare_capacity = max(0.0, capacity - float(monthly.loc[month]))
        build = min(spare_capacity, remaining)
        if build > 0:
            build_rows.append({"Month": month, "build_units": build})
            remaining -= build
    if remaining > 1e-6:
        raise ValueError(
            "Insufficient pre-November spare capacity to build the required stock under the stated rule."
        )
    build_plan = pd.DataFrame(build_rows).sort_values("Month") if build_rows else pd.DataFrame(columns=["Month", "build_units"])
    start_month = int(build_plan["Month"].min()) if not build_plan.empty else None
    monthly_table = pd.DataFrame({"Month": range(1, 13), "average_units": monthly.values})
    monthly_table["capacity"] = capacity
    monthly_table["capacity_gap"] = monthly_table["average_units"] - capacity
    return {
        "monthly": monthly_table,
        "stock_needed_on_first": stock_needed,
        "stock_needed_nov_1": float(target_stock_nov_1),
        "build_plan": build_plan,
        "start_month": start_month,
    }


def decision_3_retire_sku(
    df: pd.DataFrame,
    sku: str = "SKU-9325",
    affected_wholesalers: tuple[str, ...] = (
        "Pichon", "Bourgeois", "De Sousa", "Bruneau Coulon S.A."
    ),
    analysis_year: int = 2024,
    margin_rate: float = 0.30,
    annual_savings: float = 150_000,
) -> dict[str, object]:
    _require(df, {"Year", "Order_ID", "SKU_Name", "Sales", "Location"})
    year_df = df.loc[df["Year"].eq(analysis_year)].copy()
    if year_df.empty:
        raise ValueError(f"No records found for analysis year {analysis_year}.")

    sku_sales = float(year_df.loc[year_df["SKU_Name"].eq(sku), "Sales"].sum())
    target_wholesaler_lines = year_df[
        year_df["Location"].isin(affected_wholesalers) & year_df["SKU_Name"].eq(sku)
    ]
    affected_order_keys = target_wholesaler_lines[["Location", "Order_ID"]].drop_duplicates()
    affected_orders = year_df.merge(affected_order_keys, on=["Location", "Order_ID"], how="inner")
    other_parts_sales = float(affected_orders.loc[~affected_orders["SKU_Name"].eq(sku), "Sales"].sum())
    affected_orders_total_sales = float(affected_orders["Sales"].sum())
    sku_margin = sku_sales * margin_rate
    other_parts_margin = other_parts_sales * margin_rate
    total_margin_at_risk = sku_margin + other_parts_margin
    net_advantage_of_retiring = annual_savings - total_margin_at_risk
    return {
        "analysis_year": analysis_year,
        "sku_sales": sku_sales,
        "sku_margin_at_risk": sku_margin,
        "affected_orders_other_parts_sales": other_parts_sales,
        "affected_orders_total_sales": affected_orders_total_sales,
        "other_parts_margin_at_risk": other_parts_margin,
        "total_margin_at_risk": total_margin_at_risk,
        "annual_savings": annual_savings,
        "net_advantage_of_retiring": net_advantage_of_retiring,
        "retire_under_case_rule": bool(net_advantage_of_retiring > 0),
        "affected_order_count": int(affected_order_keys.shape[0]),
    }


def decision_4_carpentier(
    df: pd.DataFrame,
    customer: str = "Carpentier",
    failure_probability: float = 0.25,
    agreement_cost: float = 15_000,
    retention_without: float = 0.30,
    retention_with: float = 0.80,
    margin_rate: float = 0.30,
    analysis_year: int = 2024,
) -> dict[str, object]:
    _require(df, {"Year", "Location", "Sales", "SKU_Name", "region"})
    year_df = df.loc[df["Year"].eq(analysis_year)].copy()
    if year_df.empty:
        raise ValueError(f"No records found for analysis year {analysis_year}.")
    customer_df = year_df.loc[year_df["Location"].eq(customer)]
    if customer_df.empty:
        raise ValueError(f"No records found for wholesaler {customer!r} in {analysis_year}.")
    regions = customer_df["region"].dropna().unique()
    if len(regions) != 1:
        raise ValueError(f"Expected one region for {customer}, found: {regions.tolist()}")
    region = regions[0]
    region_df = year_df.loc[year_df["region"].eq(region)]
    company_sales = float(year_df["Sales"].sum())
    region_sales = float(region_df["Sales"].sum())
    customer_sales = float(customer_df["Sales"].sum())
    annual_margin = customer_sales * margin_rate
    retention_gain = retention_with - retention_without
    incremental_margin_saved_if_failure = annual_margin * retention_gain
    expected_margin_saved = failure_probability * incremental_margin_saved_if_failure
    expected_net_benefit = expected_margin_saved - agreement_cost
    break_even_probability = (
        agreement_cost / incremental_margin_saved_if_failure
        if incremental_margin_saved_if_failure > 0 else float("inf")
    )

    by_sku = (
        region_df.groupby("SKU_Name")["Sales"].sum().rename("region_sales").to_frame()
        .join(customer_df.groupby("SKU_Name")["Sales"].sum().rename("customer_sales"), how="left")
        .fillna({"customer_sales": 0.0})
    )
    by_sku["customer_share_of_region_sku_pct"] = (
        by_sku["customer_sales"] / by_sku["region_sales"].where(by_sku["region_sales"].ne(0)) * 100
    )
    by_sku = by_sku.sort_values("customer_share_of_region_sku_pct", ascending=False)
    return {
        "region": region,
        "company_sales": company_sales,
        "region_sales": region_sales,
        "customer_sales": customer_sales,
        "customer_share_of_company_pct": customer_sales / company_sales * 100 if company_sales else 0.0,
        "customer_share_of_region_pct": customer_sales / region_sales * 100 if region_sales else 0.0,
        "annual_margin": annual_margin,
        "incremental_margin_saved_if_failure": incremental_margin_saved_if_failure,
        "expected_margin_saved": expected_margin_saved,
        "agreement_cost": agreement_cost,
        "expected_net_benefit": expected_net_benefit,
        "break_even_failure_probability_pct": break_even_probability * 100,
        "sign_under_case_rule": bool(expected_net_benefit > 0),
        "sku_exposure": by_sku,
    }
