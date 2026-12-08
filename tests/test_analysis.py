import pandas as pd
import pytest

from src.analysis import (
    decision_1_bonus_plan,
    decision_2_stock_build,
    decision_3_retire_sku,
    decision_3_sensitivity_by_year,
    decision_4_carpentier,
)


def test_decision_1_compares_pre_and_post_averages():
    df = pd.DataFrame({
        "Year": [2020, 2021, 2022, 2023, 2024],
        "Quantity": [100, 120, 90, 100, 110],
        "Sales": [1000, 1200, 990, 1100, 1210],
    })
    result = decision_1_bonus_plan(df, 2022)
    assert result["average_units_before"] == pytest.approx(110)
    assert result["average_units_after"] == pytest.approx(100)
    assert result["renew_under_case_rule"] is False


def test_decision_2_returns_stock_requirement_and_latest_build_plan():
    rows = []
    for year in range(2020, 2025):
        for month in range(1, 13):
            qty = 140 if month <= 10 else (220 if month == 11 else 210)
            rows.append({"Year": year, "Month": month, "Quantity": qty})
    result = decision_2_stock_build(pd.DataFrame(rows), capacity=190)
    assert result["stock_needed_nov_1"] == pytest.approx(50)
    assert result["build_plan"]["build_units"].sum() == pytest.approx(50)
    assert result["start_month"] == 10


def test_decision_3_includes_only_other_lines_in_orders_with_target_sku():
    df = pd.DataFrame([
        {"Year": 2024, "Order_ID": "O1", "SKU_Name": "SKU-9325", "Sales": 100, "Location": "Pichon"},
        {"Year": 2024, "Order_ID": "O1", "SKU_Name": "SKU-1111", "Sales": 300, "Location": "Pichon"},
        {"Year": 2024, "Order_ID": "O2", "SKU_Name": "SKU-1111", "Sales": 500, "Location": "Pichon"},
    ])
    result = decision_3_retire_sku(
        df, affected_wholesalers=("Pichon",), annual_savings=150, margin_rate=0.30
    )
    assert result["sku_sales"] == pytest.approx(100)
    assert result["affected_orders_other_parts_sales"] == pytest.approx(300)
    assert result["total_margin_at_risk"] == pytest.approx(120)
    assert result["affected_order_count"] == 1


def test_decision_3_sensitivity_runs_each_year():
    df = pd.DataFrame([
        {"Year": y, "Order_ID": f"O{y}", "SKU_Name": "SKU-9325", "Sales": 100, "Location": "Pichon"}
        for y in range(2020, 2025)
    ])
    result = decision_3_sensitivity_by_year(
        df, affected_wholesalers=("Pichon",), annual_savings=50, margin_rate=0.30
    )
    assert len(result) == 5
    assert result["retire_under_case_rule"].all()


def test_decision_4_expected_value_and_sku_exposure():
    df = pd.DataFrame([
        {"Year": 2024, "Location": "Carpentier", "Sales": 100_000, "SKU_Name": "SKU-1", "region": "R1"},
        {"Year": 2024, "Location": "Other", "Sales": 100_000, "SKU_Name": "SKU-1", "region": "R1"},
    ])
    result = decision_4_carpentier(df)
    assert result["customer_share_of_company_pct"] == pytest.approx(50)
    assert result["incremental_margin_saved_if_failure"] == pytest.approx(15_000)
    assert result["expected_margin_saved"] == pytest.approx(3_750)
    assert result["break_even_failure_probability_pct"] == pytest.approx(100)
    assert result["sku_over_40_pct_count"] == 1
