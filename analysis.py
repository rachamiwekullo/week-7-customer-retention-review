from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


script_dir = Path(__file__).resolve().parent
data_dir = script_dir.parent / "DAY 2"
workbook_path = data_dir / "otieno_orders_cleaned.xlsx"
if not workbook_path.exists():
    workbook_path = data_dir / "otieno_orders_cleaned_new.xlsx"
if not workbook_path.exists():
    raise FileNotFoundError(
        "Could not find otieno_orders_cleaned.xlsx or "
        "otieno_orders_cleaned_new.xlsx in the DAY 2 folder."
    )

df = pd.read_excel(workbook_path)
df = df.rename(
    columns={
        "Order Date": "order_date",
        "Customer": "customer",
        "County": "county",
        "Line_Total_KES": "revenue",
    }
)
required_columns = {"order_date", "customer", "county", "revenue"}
missing_columns = required_columns.difference(df.columns)
if missing_columns:
    raise ValueError(
        f"Cleaned workbook is missing required columns: {', '.join(sorted(missing_columns))}"
    )

df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
df = df.dropna(subset=["order_date", "customer", "revenue"]).copy()
df["month"] = df["order_date"].dt.month

monthly = df.pivot_table(
    index="customer",
    columns="month",
    values="revenue",
    aggfunc="sum",
    fill_value=0,
)
monthly = monthly.reindex(columns=[8, 9], fill_value=0).rename(
    columns={8: "Aug", 9: "Sep"}
)


def status(row: pd.Series) -> str:
    if row["Aug"] > 0 and row["Sep"] == 0:
        return "Lapsed"
    if row["Aug"] > 0 and row["Sep"] < 0.5 * row["Aug"]:
        return "Declining"
    return "Active"


monthly["status"] = monthly.apply(status, axis=1)
print(monthly["status"].value_counts().to_string())
print()

at_risk = monthly[monthly["status"] != "Active"].sort_values(
    "Aug", ascending=False
)
aug_total = monthly["Aug"].sum()
sep_total = monthly["Sep"].sum()
aug_risk_revenue = at_risk["Aug"].sum()
risk_value = aug_risk_revenue - at_risk["Sep"].sum()
aug_risk_share = aug_risk_revenue / aug_total if aug_total else 0

print(f"Customers at risk: {len(at_risk)} of {len(monthly)}")
print(
    f"August revenue from them: KES {aug_risk_revenue:,.0f} "
    f"({aug_risk_share:.0%} of August)"
)
print(f"Monthly revenue lost if none return: KES {risk_value:,.0f}")
print()
print(at_risk.head(5).to_string())
print()

last_order = (
    df.groupby("customer")["order_date"].max().dt.date.rename("last_order")
)
county = (
    df.groupby("customer")["county"]
    .agg(lambda values: values.mode().iloc[0])
    .rename("county")
)
export = at_risk.join([last_order, county]).reset_index()

output_dir = script_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)
export.to_excel(output_dir / "at_risk_customers.xlsx", index=False)

monthly_change = sep_total / aug_total - 1 if aug_total else 0
print(
    f"Aug: KES {aug_total:,.0f} | Sep: KES {sep_total:,.0f} "
    f"| change {monthly_change:+.1%}"
)
print()

by_status = monthly.groupby("status")[["Aug", "Sep"]].sum()
by_status["change"] = by_status["Sep"] - by_status["Aug"]
print(by_status.to_string())
print()

risk_by_county = export.groupby("county")["Aug"].sum().sort_values(
    ascending=False
)
print(risk_by_county.head(4).to_string())
print()

top3 = monthly["Sep"].nlargest(3)
top3_share = top3.sum() / sep_total if sep_total else 0
print(f"Top 3 share of September: {top3_share:.0%} ({', '.join(top3.index)})")


charts_dir = script_dir / "charts"
charts_dir.mkdir(parents=True, exist_ok=True)

def save_chart(fig: plt.Figure, filename: str) -> None:
    chart_path = charts_dir / filename
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)
    print(f"Saved {chart_path.relative_to(script_dir)}")


# 1. At-risk customers
fig, ax = plt.subplots(figsize=(9, 5))
colors = [
    "#c62828" if customer_status == "Lapsed" else "#ef9a9a"
    for customer_status in at_risk["status"]
]
ax.barh(at_risk.index[::-1], at_risk["Aug"][::-1], color=colors[::-1])
ax.set_title(
    f"{len(at_risk)} customers at risk: KES {aug_risk_revenue / 1e6:.2f}M "
    "of August revenue\n"
    "Dark red = no September revenue. Light red = revenue down by more than half.",
    loc="left",
)
ax.set_xlabel("August net revenue (KES)")
ax.xaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda value, _: f"{value / 1e3:,.0f}K")
)
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
save_chart(fig, "1_at_risk_customers.png")

# 2. Monthly revenue by customer status (August vs September)
status_order = ["Active", "Declining", "Lapsed"]
status_m = (
    monthly.groupby("status")[["Aug", "Sep"]]
    .sum()
    .reindex(status_order, fill_value=0)
)
pct_diff = (sep_total - aug_total) / aug_total * 100 if aug_total else 0

fig, ax = plt.subplots(figsize=(9, 5))
x = np.arange(2)
palette = {"Active": "#1e88e5", "Declining": "#ef9a9a", "Lapsed": "#c62828"}
bottoms = np.zeros(2)
for customer_status in status_order:
    values = np.array(
        [
            status_m.loc[customer_status, "Aug"],
            status_m.loc[customer_status, "Sep"],
        ]
    )
    ax.bar(x, values, 0.45, bottom=bottoms, label=customer_status,
           color=palette[customer_status])
    bottoms += values
ax.set_xticks(x)
ax.set_xticklabels(["August", "September"])
ax.set_title(
    f"Headline revenue moved {pct_diff:+.1f}% "
    f"(KES {aug_total / 1e6:.2f}M to KES {sep_total / 1e6:.2f}M)\n"
    f"Net revenue from at-risk customers decreased by KES {risk_value / 1e6:.2f}M.",
    loc="left",
)
ax.set_ylabel("Net revenue (KES)")
ax.yaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda value, _: f"{value / 1e6:.1f}M")
)
ax.legend(frameon=False)
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
save_chart(fig, "2_monthly_status_mix.png")

# 3. County revenue change (August to September)
chart_df = df.assign(month_name=df["order_date"].dt.strftime("%b"))
county_m = chart_df.pivot_table(
    index="county",
    columns="month_name",
    values="revenue",
    aggfunc="sum",
    fill_value=0,
).reindex(columns=["Aug", "Sep"], fill_value=0)
county_m["change"] = county_m["Sep"] - county_m["Aug"]
county_sorted = county_m.sort_values("change")

fig, ax = plt.subplots(figsize=(9, 5))
county_colors = [
    "#c62828" if value < 0 else "#2e7d32"
    for value in county_sorted["change"]
]
ax.barh(
    county_sorted.index[::-1],
    county_sorted["change"][::-1],
    color=county_colors[::-1],
)
ax.axvline(0, color="#444444", linewidth=0.9)
ax.set_title(
    "Net revenue change by county (August to September)\n"
    "Red = contraction. Green = growth.",
    loc="left",
)
ax.set_xlabel("Net revenue change (KES)")
ax.xaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda value, _: f"{value / 1e3:+,.0f}K")
)
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
save_chart(fig, "3_county_revenue_change.png")

# 4. Top customers' share of September revenue
top_sep = monthly.sort_values("Sep", ascending=False)
top_plot = top_sep["Sep"].head(6)
top3_names = ", ".join(top_plot.index[:3])

fig, ax = plt.subplots(figsize=(9, 5))
top_colors = [
    "#1565c0" if index < 3 else "#90caf9"
    for index in range(len(top_plot))
]
ax.barh(top_plot.index[::-1], top_plot.values[::-1], color=top_colors[::-1])
ax.set_title(
    f"Top 3 buyers generate {top3_share:.0%} of September revenue\n"
    f"Top 3: {top3_names}.",
    loc="left",
)
ax.set_xlabel("September net revenue (KES)")
ax.xaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda value, _: f"{value / 1e3:,.0f}K")
)
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
save_chart(fig, "4_top_customer_concentration.png")