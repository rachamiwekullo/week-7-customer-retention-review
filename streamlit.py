"""
Otieno Orders - Customer Retention Dashboard
Run:  streamlit run streamlit.py
"""
from io import BytesIO
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Otieno Orders Dashboard", page_icon="📊", layout="wide")

data_dir = Path(__file__).resolve().parent.parent / "DAY 2"
DEFAULT_FILE = data_dir / "otieno_orders_cleaned.xlsx"
if not DEFAULT_FILE.exists():
    DEFAULT_FILE = data_dir / "otieno_orders_cleaned_new.xlsx"
STATUS_COLORS = {"Active": "#1e88e5", "Declining": "#ef9a9a", "Lapsed": "#c62828"}
STATUS_ORDER = ["Active", "Declining", "Lapsed"]


# ----------------------------------------------------------------- data
@st.cache_data(show_spinner=False)
def load_data(source) -> pd.DataFrame:
    if isinstance(source, (str, Path)):
        name = str(source).lower()
    else:
        name = source.name.lower()
    df = pd.read_excel(source) if name.endswith((".xlsx", ".xls")) else pd.read_csv(source)
    df = df.rename(
        columns={
            "Order Date": "order_date",
            "Order No": "order_no",
            "Customer": "customer",
            "County": "county",
            "Product": "product",
            "Qty": "qty",
            "Unit Price": "unit_price",
            "Return_Flag": "return_flag",
            "Line_Total_KES": "revenue",
        }
    )
    required = {"order_date", "customer", "county", "revenue"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if "product" not in df.columns:
        df["product"] = "All products"
    if "return_flag" not in df.columns:
        df["return_flag"] = "NORMAL"
    customer_names = df["customer"].astype("string").str.strip()
    present_names = customer_names[customer_names.notna() & customer_names.ne("")]
    already_anonymized = present_names.str.fullmatch(r"Customer \d{3}").all()
    if not already_anonymized:
        customer_aliases = {
            name: f"Customer {index:03d}"
            for index, name in enumerate(sorted(present_names.unique()), start=1)
        }
        customer_names = customer_names.map(customer_aliases)
    df["customer"] = customer_names
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df = df.dropna(subset=["order_date", "customer", "revenue"]).copy()
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df


def classify(base: float, comp: float, threshold: float) -> str:
    if base > 0 and comp == 0:
        return "Lapsed"
    if base > 0 and comp < threshold * base:
        return "Declining"
    return "Active"


def kes(x: float) -> str:
    return f"KES {x:,.0f}"


def millions(x: float) -> str:
    return f"KES {x / 1e6:,.2f}M"


# ----------------------------------------------------------------- sidebar
st.sidebar.title("Filters")
uploaded = st.sidebar.file_uploader("Upload data (CSV/XLSX)", type=["csv", "xlsx"])
source = uploaded if uploaded else DEFAULT_FILE
if not uploaded and not DEFAULT_FILE.exists():
    st.info("Upload the cleaned CSV/XLSX file in the sidebar.")
    st.stop()

try:
    raw = load_data(source)
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load data: {e}")
    st.stop()

months = sorted(raw["month"].unique())
if len(months) < 2:
    st.warning("Need at least two months of data to compare.")
    st.stop()

st.sidebar.subheader("Compare periods")
base_m = st.sidebar.selectbox("Base month", months, index=len(months) - 2)
comp_options = [m for m in months if m != base_m]
comp_m = st.sidebar.selectbox("Comparison month", comp_options, index=len(comp_options) - 1)

threshold_pct = st.sidebar.slider(
    "'Declining' if comparison revenue falls below … % of base",
    min_value=10, max_value=90, value=50, step=5,
)
threshold = threshold_pct / 100

st.sidebar.subheader("Slice the data")
counties = sorted(raw["county"].dropna().unique())
sel_counties = st.sidebar.multiselect("County", counties, default=counties)
products = sorted(raw["product"].dropna().unique())
sel_products = st.sidebar.multiselect("Product", products, default=products)

has_returns = (raw["return_flag"] != "NORMAL").any()
include_returns = st.sidebar.toggle(
    "Include returns (negative lines)", value=True,
    help="Rows flagged RETURN_REVIEW carry negative revenue. Turn off to see gross sales only.",
) if has_returns else True

status_filter = st.sidebar.multiselect("Customer status", STATUS_ORDER, default=STATUS_ORDER)
min_base = st.sidebar.number_input(
    f"Min. {base_m} revenue per customer (KES)", min_value=0, value=0, step=10000,
    help="Hide small accounts to focus on the ones that matter.",
)
search = st.sidebar.text_input("Search customer")

# ----------------------------------------------------------------- filtering
df = raw[raw["county"].isin(sel_counties) & raw["product"].isin(sel_products)]
if not include_returns:
    df = df[df["return_flag"] == "NORMAL"]
df = df[df["month"].isin([base_m, comp_m])]

if df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

cust = df.pivot_table(index="customer", columns="month", values="revenue",
                      aggfunc="sum", fill_value=0).reindex(columns=[base_m, comp_m], fill_value=0)
cust.columns = ["Base", "Comp"]
cust["status"] = [classify(b, c, threshold) for b, c in zip(cust["Base"], cust["Comp"])]
cust["change"] = cust["Comp"] - cust["Base"]
cust["change_pct"] = (cust["change"] / cust["Base"].where(cust["Base"] != 0)) * 100
main_county = df.groupby("customer")["county"].agg(lambda s: s.mode().iloc[0])
last_order = df.groupby("customer")["order_date"].max().dt.date
cust = cust.join(main_county.rename("county")).join(last_order.rename("last_order"))

view = cust[cust["status"].isin(status_filter) & (cust["Base"] >= min_base)]
if search:
    view = view[view.index.str.contains(search, case=False, na=False)]

if view.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# ----------------------------------------------------------------- header + KPIs
st.title("📊 Customer Retention Dashboard")
st.caption(f"Comparing **{base_m}** → **{comp_m}**  |  {len(view)} of {len(cust)} customers shown")

base_total, comp_total = view["Base"].sum(), view["Comp"].sum()
at_risk = view[view["status"] != "Active"]
risk_base = at_risk["Base"].sum()
risk_loss = at_risk["Base"].sum() - at_risk["Comp"].sum()
top3 = view["Comp"].nlargest(3)
top3_share = top3.sum() / comp_total if comp_total else 0
headline = (comp_total / base_total - 1) if base_total else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(f"{base_m} revenue", millions(base_total))
k2.metric(f"{comp_m} revenue", millions(comp_total), f"{headline:+.1%}")
k3.metric("Customers at risk", f"{len(at_risk)} / {len(view)}",
          f"{len(at_risk) / len(view):.0%} of shown", delta_color="off")
k4.metric("Revenue lost from at-risk", millions(risk_loss),
          f"{risk_base / base_total:.0%} of {base_m}" if base_total else None, delta_color="off")
k5.metric("Top-3 concentration", f"{top3_share:.0%}", f"of {comp_m} revenue", delta_color="off")

# key insight banner
active_gain = view.loc[view["status"] == "Active", "change"].sum()
if risk_loss > 0 and active_gain > 0:
    st.info(
        f"**Hidden risk:** headline revenue moved {headline:+.1%}, but Active customers grew "
        f"{kes(active_gain)} and at-risk customers lost {kes(risk_loss)}. "
        "Growth is masking the loss."
    )

# ----------------------------------------------------------------- tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["⚠️ At-risk", "📉 Status mix", "🗺️ Counties", "🏆 Concentration", "📋 Data & export"]
)

# --- 1. at-risk
with tab1:
    st.subheader("At-risk customers ranked by base-month revenue")
    if at_risk.empty:
        st.success("No at-risk customers under the current filters.")
    else:
        risk_chart_data = (
            at_risk.sort_values("Base")
            .rename_axis("customer")
            .reset_index()
        )
        risk_chart = (
            alt.Chart(risk_chart_data)
            .mark_bar()
            .encode(
                x=alt.X("Base:Q", title=f"{base_m} revenue (KES)"),
                y=alt.Y(
                    "customer:N",
                    sort=risk_chart_data["customer"].tolist(),
                    title=None,
                ),
                color=alt.Color(
                    "status:N",
                    scale=alt.Scale(
                        domain=STATUS_ORDER,
                        range=[STATUS_COLORS[status] for status in STATUS_ORDER],
                    ),
                    legend=alt.Legend(title="Status"),
                ),
                tooltip=[
                    alt.Tooltip("customer:N", title="Customer"),
                    alt.Tooltip("Base:Q", title=f"{base_m} revenue", format=",.0f"),
                    alt.Tooltip("Comp:Q", title=f"{comp_m} revenue", format=",.0f"),
                    alt.Tooltip("status:N", title="Status"),
                    alt.Tooltip("county:N", title="County"),
                    alt.Tooltip("last_order:T", title="Last order"),
                ],
            )
            .properties(height=max(350, 34 * len(risk_chart_data)))
        )
        st.altair_chart(
            risk_chart,
            width="stretch",
            alt="At-risk customers ranked by base-month revenue and retention status",
        )
        st.caption("Dark red = no revenue in the comparison month. Light red = revenue below the threshold you set.")

# --- 2. status mix
with tab2:
    st.subheader("Revenue by customer status")
    sm = (view.groupby("status")[["Base", "Comp"]].sum()
          .reindex(STATUS_ORDER, fill_value=0))
    status_chart_data = (
        sm.rename_axis("status")
        .reset_index()
        .melt(
            id_vars="status",
            value_vars=["Base", "Comp"],
            var_name="period",
            value_name="revenue",
        )
    )
    status_chart_data["period"] = status_chart_data["period"].replace(
        {"Base": base_m, "Comp": comp_m}
    )
    status_chart = (
        alt.Chart(status_chart_data)
        .mark_bar()
        .encode(
            x=alt.X("period:N", sort=[base_m, comp_m], title=None),
            y=alt.Y("revenue:Q", stack="zero", title="Revenue (KES)"),
            color=alt.Color(
                "status:N",
                scale=alt.Scale(
                    domain=STATUS_ORDER,
                    range=[STATUS_COLORS[status] for status in STATUS_ORDER],
                ),
                legend=alt.Legend(title="Status"),
            ),
            tooltip=[
                alt.Tooltip("period:N", title="Period"),
                alt.Tooltip("status:N", title="Status"),
                alt.Tooltip("revenue:Q", title="Revenue", format=",.0f"),
            ],
        )
        .properties(height=450)
    )
    c1, c2 = st.columns([3, 2])
    c1.altair_chart(
        status_chart,
        width="stretch",
        alt="Revenue by customer status for the selected base and comparison months",
    )
    t = sm.copy()
    t["Change"] = t["Comp"] - t["Base"]
    t["Customers"] = view["status"].value_counts().reindex(STATUS_ORDER, fill_value=0)
    t = t.rename(columns={"Base": base_m, "Comp": comp_m})
    c2.dataframe(t.style.format({base_m: "{:,.0f}", comp_m: "{:,.0f}", "Change": "{:+,.0f}"}),
                 width="stretch", alt="Revenue change and customer counts by status")
    c2.caption("A flat total can hide big movements underneath. Compare the colours, not just the bar height.")

# --- 3. counties
with tab3:
    st.subheader("Revenue change by county")
    cm = (df[df["customer"].isin(view.index)]
          .pivot_table(index="county", columns="month", values="revenue",
                       aggfunc="sum", fill_value=0)
          .reindex(columns=[base_m, comp_m], fill_value=0))
    cm["change"] = cm[comp_m] - cm[base_m]
    cm = cm.sort_values("change")
    county_chart_data = cm.rename_axis("county").reset_index()
    county_chart = (
        alt.Chart(county_chart_data)
        .mark_bar()
        .encode(
            x=alt.X("change:Q", title="Revenue change (KES)"),
            y=alt.Y(
                "county:N",
                sort=alt.SortField(field="change", order="ascending"),
                title=None,
            ),
            color=alt.condition(
                alt.datum.change < 0,
                alt.value("#c62828"),
                alt.value("#2e7d32"),
            ),
            tooltip=[
                alt.Tooltip("county:N", title="County"),
                alt.Tooltip("change:Q", title="Revenue change", format="+,.0f"),
            ],
        )
        .properties(height=max(350, 36 * len(county_chart_data)))
    )
    c1, c2 = st.columns([3, 2])
    c1.altair_chart(
        county_chart,
        width="stretch",
        alt="Net revenue change by county between the selected months",
    )
    if not at_risk.empty:
        rc = (at_risk.groupby("county")["Base"].sum().sort_values(ascending=False)
              .rename(f"{base_m} revenue at risk").to_frame())
        c2.markdown("**Revenue at risk by county**")
        c2.dataframe(
            rc.style.format("{:,.0f}"),
            width="stretch",
            alt=f"{base_m} revenue at risk by county",
        )

# --- 4. concentration
with tab4:
    st.subheader(f"Top buyers in {comp_m}")
    n = st.slider("Number of customers", 3, 15, 6)
    top = view["Comp"].nlargest(n).rename_axis("customer").reset_index()
    top["rank_group"] = [
        "Top 3" if rank < 3 else "Other" for rank in range(len(top))
    ]
    top_chart = (
        alt.Chart(top)
        .mark_bar()
        .encode(
            x=alt.X("Comp:Q", title=f"{comp_m} revenue (KES)"),
            y=alt.Y("customer:N", sort=top["customer"].tolist(), title=None),
            color=alt.Color(
                "rank_group:N",
                scale=alt.Scale(
                    domain=["Top 3", "Other"],
                    range=["#1565c0", "#90caf9"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("customer:N", title="Customer"),
                alt.Tooltip("Comp:Q", title=f"{comp_m} revenue", format=",.0f"),
            ],
        )
        .properties(height=max(350, 40 * len(top)))
    )
    c1, c2 = st.columns([3, 2])
    c1.altair_chart(
        top_chart,
        width="stretch",
        alt=f"Top customers by revenue in {comp_m}",
    )
    c2.metric("Top 3 share", f"{top3_share:.0%}")
    c2.write("Top 3: " + ", ".join(top3.index))
    c2.caption("High concentration means losing one big account hurts more than losing many small ones.")

# --- 5. data & export
with tab5:
    st.subheader("Customer table")
    out = view.reset_index().rename(columns={
        "customer": "Customer", "Base": f"{base_m}", "Comp": f"{comp_m}",
        "status": "Status", "change": "Change", "change_pct": "Change %",
        "county": "County", "last_order": "Last order"})
    out = out.sort_values(f"{base_m}", ascending=False)
    st.dataframe(
        out.style.format({f"{base_m}": "{:,.0f}", f"{comp_m}": "{:,.0f}",
                          "Change": "{:+,.0f}", "Change %": "{:+.0f}%"}, na_rep="–"),
        width="stretch",
        hide_index=True,
        alt="Customer revenue, retention status, and last order date",
    )
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Download customers (CSV)", out.to_csv(index=False).encode(),
                       "customers.csv", "text/csv")
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        out[out["Status"] != "Active"].to_excel(xw, sheet_name="At risk", index=False)
        out.to_excel(xw, sheet_name="All customers", index=False)
    d2.download_button("⬇️ Download at-risk list (Excel)", buf.getvalue(),
                       "at_risk_customers.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.caption("'Lapsed' means no revenue in the comparison month, so treat the list as "
               "'check with these customers', not 'confirmed lost'.")