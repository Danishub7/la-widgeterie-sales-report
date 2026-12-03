"""Manager-readable charts for the four case decisions."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _save(fig, output_path: Path | str | None):
    fig.tight_layout()
    if output_path is not None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=180, bbox_inches="tight")
    return fig


def chart_bonus_plan(result: dict, output_path: Path | str | None = None):
    yearly = result["yearly"]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(yearly["Year"].astype(str), yearly["units"], label="Units sold")
    ax.set_ylabel("Units sold")
    ax.set_xlabel("Year")
    ax.set_title("Annual unit sales before and after bonus plan launch")
    ax.axhline(result["average_units_before"], linestyle="--", label="Pre-plan average")
    ax.axhline(result["average_units_after"], linestyle=":", label="With-plan average")
    ax.legend()
    return _save(fig, output_path)


def chart_stock_build(result: dict, output_path: Path | str | None = None):
    monthly = result["monthly"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(monthly["Month"], monthly["average_units"], label="Five-year average units")
    ax.axhline(monthly["capacity"].iloc[0], linestyle="--", label="Monthly capacity")
    ax.set_xticks(range(1, 13), MONTH_LABELS)
    ax.set_ylabel("Units")
    ax.set_title("Average monthly units versus plant capacity")
    ax.legend()
    return _save(fig, output_path)


def chart_sku_retirement(result: dict, output_path: Path | str | None = None):
    labels = ["SKU-9325 margin", "Other parts in affected orders", "Annual savings"]
    values = [result["sku_margin_at_risk"], result["other_parts_margin_at_risk"], result["annual_savings"]]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, values)
    ax.set_ylabel("EUR per year")
    ax.set_title("Margin at risk versus annual savings from retiring SKU-9325")
    ax.tick_params(axis="x", rotation=10)
    return _save(fig, output_path)


def chart_carpentier_exposure(result: dict, output_path: Path | str | None = None):
    exposure = result["sku_exposure"].head(10).sort_values("customer_share_of_region_sku_pct")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(exposure.index.astype(str), exposure["customer_share_of_region_sku_pct"])
    ax.set_xlabel("Carpentier share of regional SKU sales (%)")
    ax.set_title("Regional SKU exposure to Carpentier (top 10 parts)")
    return _save(fig, output_path)
