import json
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data
def load():
    df = pd.read_parquet("data/cleaned_delivered.parquet")
    stores = pd.read_csv("data/stores.csv")
    exp = pd.read_csv("data/experiment_assignment.csv")
    with open("data/cost_sheet.json") as f:
        cs = json.load(f)
    df = df.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    df["experiment_group"] = df["experiment_group"].fillna("unassigned")
    df["hour_band"] = pd.cut(
        df["hour"],
        bins=[-1, 3, 11, 17, 23],
        labels=["Night (00-03)", "Morning (04-11)", "Afternoon (12-17)", "Evening (18-23)"]
    )
    return df, stores, exp, cs

df, stores, exp, cs = load()
st.title("Zippto Night Owl: Unit Economics & Experiment Dashboard")
st.caption("Cleaned Delivered Orders (316,981) | Standardized to IST (+05:30) | Launch: Week 9 (28 Sep 2026)")

st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
bands = st.sidebar.multiselect("Hour Band", df["hour_band"].cat.categories.tolist(), default=df["hour_band"].cat.categories.tolist())
weeks = st.sidebar.slider("Week Range", 1, 16, (9, 16))
groups = st.sidebar.multiselect("Experiment Group", sorted(df["experiment_group"].unique()), default=sorted(df["experiment_group"].unique()))

f = df[
    (df["city"].isin(cities)) &
    (df["hour_band"].isin(bands)) &
    (df["week_num"].between(weeks[0], weeks[1])) &
    (df["experiment_group"].isin(groups))
].copy()

n_days = max(1, (f["created_at_ist"].max().floor("D") - f["created_at_ist"].min().floor("D")).days + 1) if len(f) else 1
fixed_cost = len(stores[(stores["city"].isin(cities)) & (stores["night_enabled"] == True)]) * n_days * cs["night_store_cost_per_store_per_night_inr"] if "Night (00-03)" in bands else 0.0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Orders", f"{len(f):,}")
c2.metric("Net GMV", f"Rs.{f['net_gmv'].sum():,.0f}")
c3.metric("AOV", f"Rs.{f['gmv'].mean():,.1f}" if len(f) else "Rs.0")
c4.metric("Margin/Order", f"Rs.{(f['contrib_before_store'].sum() - fixed_cost) / len(f):,.2f}" if len(f) else "Rs.0")
c5.metric("Repeat Rate", f"{(f.groupby('customer_id')['order_id'].count() >= 2).mean() * 100:.1f}%" if len(f) else "0%")
c6.metric("On-Time %", f"{(f['delivered_minutes'] <= f['promised_minutes']).mean() * 100:.1f}%" if len(f) else "0%")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Weekly Orders (Day vs Night)")
    wk = f.groupby(["week_num", "day_night"], as_index=False).agg(orders=("order_id", "count"))
    st.plotly_chart(px.bar(wk, x="week_num", y="orders", color="day_night", barmode="group"), use_container_width=True)

with col2:
    st.subheader("Hourly Variable Margin (IST)")
    hr = f.groupby("hour", as_index=False).agg(margin=("contrib_before_store", "mean"))
    fig_hr = px.line(hr, x="hour", y="margin", markers=True)
    fig_hr.add_hline(y=0, line_dash="dash", line_color="red")
    st.plotly_chart(fig_hr, use_container_width=True)

st.subheader("A/B Experiment Readout: Weekly Novelty Decay (Weeks 9–16)")
night_exp = df[(df["is_night"]) & (df["week_num"] >= 9) & (df["city"].isin(cities)) & (df["experiment_group"].isin(["control", "free_delivery"]))]
if len(night_exp) > 0:
    wk_exp = night_exp.groupby(["week_num", "experiment_group"], as_index=False).agg(orders=("order_id", "count"))
    st.plotly_chart(px.line(wk_exp, x="week_num", y="orders", color="experiment_group", markers=True), use_container_width=True)

st.subheader("City & Store Drill-Down (Night Window)")
night = f[f["is_night"]]
if len(night) > 0:
    sd = night.groupby(["city", "store_id"], as_index=False).agg(
        orders=("order_id", "count"),
        net_gmv=("net_gmv", "sum"),
        var_cm=("contrib_before_store", "sum")
    )
    sd["fixed_cost"] = n_days * cs["night_store_cost_per_store_per_night_inr"]
    sd["net_cm_per_order"] = (sd["var_cm"] - sd["fixed_cost"]) / sd["orders"]
    st.dataframe(sd.sort_values("net_cm_per_order"), use_container_width=True)
