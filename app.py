import json
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl Analytics", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_parquet("data/cleaned_delivered.parquet")
    stores = pd.read_csv("data/stores.csv")
    exp = pd.read_csv("data/experiment_assignment.csv")
    with open("data/cost_sheet.json") as f:
        cost_sheet = json.load(f)
    df = df.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    df["experiment_group"] = df["experiment_group"].fillna("unassigned")
    df["hour_band"] = pd.cut(
        df["hour"],
        bins=[-1, 3, 11, 17, 23],
        labels=["Night (00-03)", "Morning (04-11)", "Afternoon (12-17)", "Evening (18-23)"]
    )
    return df, stores, exp, cost_sheet

df, stores, exp, cost_sheet = load_data()

st.title("🦉 Zippto Night Owl: Unit Economics & Experiment Dashboard")
st.caption("Cleaned Delivered Orders (316,981 orders) | Standardized to IST (+05:30) | Launch: Week 9 (28 Sep 2026)")

# --- SIDEBAR FILTERS (M5) ---
st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
hour_bands = st.sidebar.multiselect("Hour Band", df["hour_band"].cat.categories.tolist(), default=df["hour_band"].cat.categories.tolist())
weeks = st.sidebar.slider("Week Range", int(df["week_num"].min()), int(df["week_num"].max()), (9, 16))
groups = st.sidebar.multiselect("Experiment Group", sorted(df["experiment_group"].unique()), default=sorted(df["experiment_group"].unique()))

filtered = df[
    (df["city"].isin(cities)) &
    (df["hour_band"].isin(hour_bands)) &
    (df["week_num"].between(weeks[0], weeks[1])) &
    (df["experiment_group"].isin(groups))
].copy()

# --- FIXED NIGHT STORE COST ALLOCATION ---
n_days = max(1, (filtered["created_at_ist"].max().floor("D") - filtered["created_at_ist"].min().floor("D")).days + 1) if len(filtered) else 1
active_night_stores = stores[(stores["city"].isin(cities)) & (stores["night_enabled"] == True)]
fixed_store_cost = len(active_night_stores) * n_days * cost_sheet["night_store_cost_per_store_per_night_inr"] if "Night (00-03)" in hour_bands else 0.0

# --- KPI CARDS (M5) ---
total_orders = len(filtered)
net_gmv = filtered["net_gmv"].sum()
aov = filtered["gmv"].mean() if total_orders else 0
on_time_pct = (filtered["delivered_minutes"] <= filtered["promised_minutes"]).mean() * 100 if total_orders else 0
total_cm = filtered["contrib_before_store"].sum() - fixed_store_cost
cm_per_order = total_cm / total_orders if total_orders else 0
cust_orders = filtered.groupby("customer_id")["order_id"].count()
repeat_rate = (cust_orders >= 2).mean() * 100 if len(cust_orders) else 0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Orders", f"{total_orders:,}")
c2.metric("Net GMV", f"₹{net_gmv:,.0f}")
c3.metric("AOV (GMV)", f"₹{aov:,.1f}")
c4.metric("Margin / Order", f"₹{cm_per_order:,.2f}")
c5.metric("Repeat Rate", f"{repeat_rate:.1f}%")
c6.metric("On-Time %", f"{on_time_pct:.1f}%")

st.divider()

# --- CHARTS & DRILL-DOWNS ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Weekly Orders Trend (Day vs. Night)")
    wk = filtered.groupby(["week_num", "day_night"], as_index=False).agg(
        orders=("order_id", "count"),
        net_gmv=("net_gmv", "sum")
    )
    fig_wk = px.bar(wk, x="week_num", y="orders", color="day_night", barmode="group",
                    labels={"week_num": "Week", "orders": "Delivered Orders", "day_night": "Window"})
    st.plotly_chart(fig_wk, use_container_width=True)

with col2:
    st.subheader("Hourly Variable Margin Curve (IST)")
    hr = filtered.groupby("hour", as_index=False).agg(
        orders=("order_id", "count"),
        avg_var_cm=("contrib_before_store", "mean")
    )
    fig_hr = px.line(hr, x="hour", y="avg_var_cm", markers=True,
                     labels={"hour": "Hour of Day (IST)", "avg_var_cm": "Variable Margin / Order (₹)"})
    fig_hr.add_hline(y=0, line_dash="dash", line_color="red")
    st.plotly_chart(fig_hr, use_container_width=True)

st.subheader("City & Store Drill-Down (Night Window Unit Economics)")
night_only = filtered[filtered["is_night"]]
if len(night_only) > 0:
    store_drill = night_only.groupby(["city", "store_id"], as_index=False).agg(
        night_orders=("order_id", "count"),
        net_gmv=("net_gmv", "sum"),
        var_cm=("contrib_before_store", "sum"),
        on_time_pct=("delivered_minutes", lambda s: (s <= night_only.loc[s.index, "promised_minutes"]).mean() * 100)
    )
    store_drill["fixed_store_cost"] = n_days * cost_sheet["night_store_cost_per_store_per_night_inr"]
    store_drill["net_cm"] = store_drill["var_cm"] - store_drill["fixed_store_cost"]
    store_drill["net_cm_per_order"] = store_drill["net_cm"] / store_drill["night_orders"]
    st.dataframe(store_drill.sort_values("net_cm_per_order"), use_container_width=True)
else:
    st.info("Select 'Night (00-03)' in Hour Band to view night store drill-down.")
