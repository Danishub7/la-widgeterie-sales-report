"""Reusable calculations for the four La Widgeterie management decisions."""
from __future__ import annotations
import pandas as pd


def _require(df: pd.DataFrame, columns: set[str]) -> None:
    missing = columns - set(df.columns)
    if missing:
        raise ValueError(f"Analysis table is missing columns: {sorted(missing)}")


def decision_1_bonus_plan(df: pd.DataFrame, start_year: int = 2022) -> dict[str, object]:
    """Compare average annual units before and after the incentive plan."""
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
        raise ValueError("Insufficient annual unit data before or after the plan start year.")
    return {
        "yearly": yearly,
        "average_units_before": float(before),
        "average_units_after": float(after),
        "units_change": float(after - before),
        "units_change_pct": float((after / before - 1) * 100),
        "renew_under_case_rule": bool(after > before),
    }


def decision_2_stock_build(df: pd.DataFrame, capacity: float = 190_000) -> dict[str, object]:
    """Calculate the November 1 stock target and latest feasible monthly build plan."""
    _require(df, {"Year", "Month", "Quantity"})
    year_count = df["Year"].nunique()
    if year_count == 0:
        raise ValueError("No years available for the monthly demand average.")
    monthly = (
        df.groupby("Month")["Quantity"].sum()
        .reindex(range(1, 13), fill_value=0)
        .astype(float) / year_count
    )
    monthly.name = "average_units"

    stock_required: dict[int, float] = {}
    required_next_month = 0.0
    for month in range(12, 0, -1):
        required_next_month = max(0.0, required_next_month + float(monthly.loc[month]) - capacity)
        stock_required[month] = required_next_month

    target_stock = stock_required[11]
    remaining = target_stock
    build_rows: list[dict[str, float | int]] = []
    for month in range(10, 0, -1):
        if remaining <= 1e-7:
            break
        spare_capacity = max(0.0, capacity - float(monthly.loc[month]))
        build_units = min(spare_capacity, remaining)
        if build_units > 0:
            build_rows.append({"Month": month, "build_units": build_units})
            remaining -= build_units

    if remaining > 1e-6:
        raise ValueError(
            "Available pre-November spare capacity is insufficient to build the "
            "required stock under the case assumptions."
        )

    build_plan = (
        pd.DataFrame(build_rows).sort_values("Month").reset_index(drop=True)
        if build_rows else pd.DataFrame(columns=["Month", "build_units"])
    )
    monthly_table = pd.DataFrame({
        "Month": range(1, 13),
        "average_units": [float(monthly.loc[m]) for m in range(1, 13)],
    })
    monthly_table["capacity"] = capacity
    monthly_table["units_over_capacity"] = (monthly_table["average_units"] - capacity).clip(lower=0)
    monthly_table["build_units"] = 0.0
    for row in build_plan.itertuples(index=False):
        monthly_table.loc[monthly_table["Month"].eq(row.Month), "build_units"] = row.build_units

    return {
        "monthly": monthly_table,
        "stock_required_on_first": stock_required,
        "stock_needed_nov_1": float(target_stock),
        "build_plan": build_plan,
        "start_month": int(build_plan["Month"].min()) if not build_plan.empty else None,
        "unallocated_stock": float(remaining),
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
    """Compare annual savings with margin exposed by SKU and linked customer orders."""
    _require(df, {"Year", "Order_ID", "SKU_Name", "Sales", "Location"})
    year_df = df.loc[df["Year"].eq(analysis_year)].copy()
    if year_df.empty:
        raise ValueError(f"No records found for analysis year {analysis_year}.")

    sku_sales = float(year_df.loc[year_df["SKU_Name"].eq(sku), "Sales"].sum())
    sku_lines = year_df[
        year_df["Location"].isin(affected_wholesalers)
        & year_df["SKU_Name"].eq(sku)
    ]
    affected_order_keys = sku_lines[["Location", "Order_ID"]].drop_duplicates()
    affected_orders = year_df.merge(
        affected_order_keys, on=["Location", "Order_ID"], how="inner"
    )

    other_parts = affected_orders.loc[~affected_orders["SKU_Name"].eq(sku)]
    other_parts_sales = float(other_parts["Sales"].sum())
    affected_orders_total_sales = float(affected_orders["Sales"].sum())
    sku_margin = sku_sales * margin_rate
    other_parts_margin = other_parts_sales * margin_rate
    total_margin_at_risk = sku_margin + other_parts_margin
    net_advantage_of_retiring = annual_savings - total_margin_at_risk

    company_sales = float(year_df["Sales"].sum())
    affected_wholesaler_sales = float(
        year_df.loc[year_df["Location"].isin(affected_wholesalers), "Sales"].sum()
    )
    active_wholesalers = int(year_df["Location"].nunique())
    affected_wholesaler_count = int(
        year_df.loc[year_df["Location"].isin(affected_wholesalers), "Location"].nunique()
    )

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
        "affected_wholesaler_count": affected_wholesaler_count,
        "wholesaler_count": active_wholesalers,
        "affected_wholesaler_share_pct": (
            affected_wholesaler_count / active_wholesalers * 100 if active_wholesalers else 0.0
        ),
        "affected_wholesaler_sales": affected_wholesaler_sales,
        "affected_wholesaler_revenue_share_pct": (
            affected_wholesaler_sales / company_sales * 100 if company_sales else 0.0
        ),
        "other_parts_sales_by_wholesaler": (
            other_parts.groupby("Location")["Sales"].sum().sort_values(ascending=False).to_dict()
        ),
        "break_even_other_parts_loss_pct": (
            (annual_savings - sku_margin) / other_parts_margin * 100
            if other_parts_margin > 0 else float("nan")
        ),
    }


def decision_3_sensitivity_by_year(
    df: pd.DataFrame,
    years: tuple[int, ...] = (2020, 2021, 2022, 2023, 2024),
    sku: str = "SKU-9325",
    affected_wholesalers: tuple[str, ...] = (
        "Pichon", "Bourgeois", "De Sousa", "Bruneau Coulon S.A."
    ),
    margin_rate: float = 0.30,
    annual_savings: float = 150_000,
) -> pd.DataFrame:
    """Re-run the SKU retirement decision for each available year."""
    results = []
    for year in years:
        result = decision_3_retire_sku(
            df, sku, affected_wholesalers, year, margin_rate, annual_savings
        )
        results.append({
            "Year": year,
            "SKU_sales": result["sku_sales"],
            "other_parts_sales_in_at_risk_orders": result["affected_orders_other_parts_sales"],
            "margin_at_risk": result["total_margin_at_risk"],
            "annual_savings": result["annual_savings"],
            "net_advantage_of_retiring": result["net_advantage_of_retiring"],
            "retire_under_case_rule": result["retire_under_case_rule"],
        })
    return pd.DataFrame(results)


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
    """Quantify company, regional and SKU exposure plus agreement break-even risk."""
    _require(df, {"Year", "Location", "Sales", "SKU_Name", "region"})
    if not 0 <= failure_probability <= 1:
        raise ValueError("failure_probability must be between 0 and 1.")
    if not 0 <= retention_without <= 1 or not 0 <= retention_with <= 1:
        raise ValueError("Retention rates must be between 0 and 1.")

    year_df = df.loc[df["Year"].eq(analysis_year)].copy()
    customer_df = year_df.loc[year_df["Location"].eq(customer)]
    if year_df.empty or customer_df.empty:
        raise ValueError(f"Missing company or {customer} records for {analysis_year}.")

    regions = customer_df["region"].dropna().unique()
    if len(regions) != 1:
        raise ValueError(f"Expected one region for {customer}; found {regions.tolist()}.")
    region = regions[0]
    region_df = year_df.loc[year_df["region"].eq(region)]

    company_sales = float(year_df["Sales"].sum())
    region_sales = float(region_df["Sales"].sum())
    customer_sales = float(customer_df["Sales"].sum())
    annual_margin = customer_sales * margin_rate
    retention_gain = retention_with - retention_without
    incremental_margin_saved = annual_margin * retention_gain
    expected_margin_saved = failure_probability * incremental_margin_saved
    expected_net_benefit = expected_margin_saved - agreement_cost
    break_even_probability = (
        agreement_cost / incremental_margin_saved
        if incremental_margin_saved > 0 else float("inf")
    )

    region_by_sku = region_df.groupby("SKU_Name")["Sales"].sum().rename("region_sales")
    customer_by_sku = customer_df.groupby("SKU_Name")["Sales"].sum().rename("customer_sales")
    france_by_sku = year_df.groupby("SKU_Name")["Sales"].sum().rename("france_sales")
    sku_exposure = pd.concat(
        [region_by_sku, customer_by_sku, france_by_sku], axis=1
    ).fillna({"customer_sales": 0.0})
    sku_exposure["customer_share_of_region_sku_pct"] = (
        sku_exposure["customer_sales"]
        / sku_exposure["region_sales"].where(sku_exposure["region_sales"].ne(0)) * 100
    )
    sku_exposure["customer_share_of_france_sku_pct"] = (
        sku_exposure["customer_sales"]
        / sku_exposure["france_sales"].where(sku_exposure["france_sales"].ne(0)) * 100
    )
    sku_exposure = sku_exposure.sort_values(
        "customer_share_of_region_sku_pct", ascending=False
    )

    return {
        "region": region,
        "region_wholesaler_count": int(region_df["Location"].nunique()),
        "company_sales": company_sales,
        "region_sales": region_sales,
        "customer_sales": customer_sales,
        "customer_share_of_company_pct": customer_sales / company_sales * 100 if company_sales else 0.0,
        "customer_share_of_region_pct": customer_sales / region_sales * 100 if region_sales else 0.0,
        "annual_margin": annual_margin,
        "incremental_margin_saved_if_failure": incremental_margin_saved,
        "expected_margin_saved": expected_margin_saved,
        "agreement_cost": agreement_cost,
        "expected_net_benefit": expected_net_benefit,
        "break_even_failure_probability_pct": break_even_probability * 100,
        "sign_under_case_rule": bool(expected_net_benefit > 0),
        "sku_over_40_pct_count": int(
            (sku_exposure["customer_share_of_region_sku_pct"] > 40).sum()
        ),
        "sku_exposure": sku_exposure,
    }
