"""Manager-readable charts for the four case decisions."""
from pathlib import Path
import matplotlib.pyplot as plt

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
    ax.bar(yearly["Year"].astype(str), yearly["units"] / 1_000_000, label="Units sold (millions)")
    ax.axhline(result["average_units_before"] / 1_000_000, linestyle="--", label="Pre-plan unit average")
    ax.axhline(result["average_units_after"] / 1_000_000, linestyle=":", label="With-plan unit average")
    ax.set_ylabel("Units sold (millions)")
    ax.set_xlabel("Year")
    ax.set_title("Revenue rose while annual unit volume remained flat")
    ax2 = ax.twinx()
    ax2.plot(yearly["Year"].astype(str), yearly["revenue"] / 1_000_000, marker="o", label="Revenue (EUR millions)")
    ax2.set_ylabel("Revenue (EUR millions)")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    return _save(fig, output_path)


def chart_stock_build(result: dict, output_path: Path | str | None = None):
    monthly = result["monthly"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(monthly["Month"], monthly["average_units"], label="Five-year average demand")
    ax.axhline(monthly["capacity"].iloc[0], linestyle="--", label="Monthly capacity (190,000)")
    build = monthly.loc[monthly["build_units"].gt(0)]
    for row in build.itertuples(index=False):
        ax.annotate(f"Build {row.build_units:,.0f}", (row.Month, row.average_units),
                    xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xticks(range(1, 13), MONTH_LABELS)
    ax.set_ylabel("Units")
    ax.set_title("Average monthly demand, capacity and latest feasible stock build")
    ax.legend()
    return _save(fig, output_path)


def chart_sku_retirement(result: dict, output_path: Path | str | None = None):
    labels = ["SKU-9325 margin", "Other parts in affected orders", "Total margin at risk"]
    values = [
        result["sku_margin_at_risk"],
        result["other_parts_margin_at_risk"],
        result["total_margin_at_risk"],
    ]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(labels, values, label="Margin at risk")
    ax.axhline(result["annual_savings"], linestyle="--", label="Annual savings")
    ax.set_ylabel("EUR per year")
    ax.set_title("Margin lost by retiring SKU-9325 exceeds the savings")
    ax.tick_params(axis="x", rotation=10)
    ax.legend()
    return _save(fig, output_path)


def chart_carpentier_exposure(result: dict, output_path: Path | str | None = None):
    exposure = result["sku_exposure"].sort_values("customer_share_of_region_sku_pct")
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(exposure.index.astype(str), exposure["customer_share_of_region_sku_pct"])
    ax.axvline(40, linestyle="--", label="40% regional SKU exposure")
    ax.set_xlabel("Carpentier share of regional SKU sales (%)")
    ax.set_title("Carpentier concentration across parts in its region")
    ax.legend()
    return _save(fig, output_path)
