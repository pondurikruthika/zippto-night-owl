import json
import pandas as pd
import numpy as np
from scipy import stats

# ==========================================
# 1. LOAD RAW DATA
# ==========================================
orders_raw = pd.read_csv("data/orders.csv")
customers = pd.read_csv("data/customers.csv")
stores = pd.read_csv("data/stores.csv")
riders = pd.read_csv("data/riders.csv")
exp = pd.read_csv("data/experiment_assignment.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")
with open("data/cost_sheet.json") as f:
    cost_sheet = json.load(f)

print("=== M1: DATA QUALITY & CLEANING AUDIT ===")
n_raw = len(orders_raw)
print(f"Raw rows in orders.csv: {n_raw:,}")

# Issue 1: Raw UTC timestamps ('Z' suffix)
is_utc_raw = orders_raw["created_at"].astype(str).str.endswith("Z")
n_utc_raw = int(is_utc_raw.sum())
print(f"Q11 - Raw rows stamped in UTC ('Z'): {n_utc_raw:,}")

# Issue 2: Exact duplicate rows & duplicate order_ids
n_dups = int(orders_raw.duplicated().sum())
orders = orders_raw.drop_duplicates().copy()
n_dup_ids = int(orders.duplicated(subset=["order_id"]).sum())
if n_dup_ids > 0:
    orders = orders.drop_duplicates(subset=["order_id"]).copy()
total_dups_removed = n_dups + n_dup_ids
print(f"Q10 - Duplicate rows removed: {total_dups_removed:,} (After dedup: {len(orders):,})")

# Issue 3: Test orders
n_test = int(orders["is_test"].fillna(False).astype(bool).sum())
orders = orders[~orders["is_test"].fillna(False).astype(bool)].copy()
print(f"Test orders removed: {n_test:,} (After removing test: {len(orders):,})")

# Issue 4: City spellings standardization
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}
raw_cities_clean = orders["city"].astype(str).str.strip().str.lower()
n_city_fixed = int((orders["city"] != raw_cities_clean.map(city_map)).sum())
orders["city"] = raw_cities_clean.map(city_map)
print(f"City spelling/whitespace fixes applied: {n_city_fixed:,} rows")

# Issue 5: Mixed UTC and IST timestamps -> Standardize all to IST (+05:30)
ts_str = orders["created_at"].astype(str).str.strip()
utc_mask = ts_str.str.endswith("Z")

dt_utc = pd.to_datetime(ts_str[utc_mask], utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
dt_ist = pd.to_datetime(ts_str[~utc_mask], format="mixed")

orders["created_at_ist"] = pd.NaT
orders.loc[utc_mask, "created_at_ist"] = dt_utc
orders.loc[~utc_mask, "created_at_ist"] = dt_ist

orders["order_date"] = orders["created_at_ist"].dt.date
orders["hour"] = orders["created_at_ist"].dt.hour
orders["is_night"] = orders["hour"].between(0, 3)  # 00:00 to 03:59:59 IST
orders["day_night"] = np.where(orders["is_night"], "Night", "Day")

start_date = pd.Timestamp("2026-08-03")
launch_ts = pd.Timestamp("2026-09-28 00:00:00")
orders["week_num"] = ((orders["created_at_ist"] - start_date).dt.days // 7) + 1
orders["since_launch"] = orders["created_at_ist"] >= launch_ts

# Issue 6: Separate REFUNDED rows ('-R', negative GMV) & CANCELLED rows
refund_mask = (orders["status"] == "REFUNDED") | (orders["gmv"] < 0)
refunds = orders[refund_mask].copy()
refunds["orig_order_id"] = refunds["order_id"].astype(str).str.replace("-R", "", regex=False)
refund_by_order = refunds.groupby("orig_order_id")["gmv"].sum().abs().rename("refunded_gmv")

cancelled_mask = (orders["status"] == "CANCELLED") & (~refund_mask)
n_refund_rows = int(refund_mask.sum())
n_cancelled_rows = int(cancelled_mask.sum())

delivered = orders[orders["status"] == "DELIVERED"].copy()
delivered = delivered.merge(refund_by_order, left_on="order_id", right_index=True, how="left")
delivered["refunded_gmv"] = delivered["refunded_gmv"].fillna(0.0)
delivered["is_refunded"] = delivered["refunded_gmv"] > 0
delivered["net_gmv"] = delivered["gmv"] - delivered["refunded_gmv"]

print(f"Refund rows separated: {n_refund_rows:,} | Cancelled rows removed: {n_cancelled_rows:,}")
print(f"Q1 - Final cleaned DELIVERED orders (all 16 weeks): {len(delivered):,}\n")

# ==========================================
# 2. UNIT ECONOMICS & COST MODELING (M2)
# ==========================================
delivered = delivered.merge(rider_costs, on="hour", how="left")
delivered = delivered.merge(stores[["store_id", "night_enabled"]], on="store_id", how="left")

gm_rate = cost_sheet["gross_margin_on_goods"]          # 0.22
pkg_cost = cost_sheet["packaging_cost_per_order"]        # 7.0
night_store_daily = cost_sheet["night_store_cost_per_store_per_night_inr"]  # 2300.0

delivered["net_revenue"] = gm_rate * (delivered["net_gmv"] - delivered["discount"]) + delivered["delivery_fee"]
delivered["variable_cost"] = delivered["rider_cost_per_order"] + pkg_cost
delivered["contrib_before_store"] = delivered["net_revenue"] - delivered["variable_cost"]

post = delivered[delivered["since_launch"]].copy()

max_ts = delivered["created_at_ist"].max()
all_post_dates = pd.date_range(launch_ts.floor("D"), max_ts.floor("D"), freq="D")
n_post_nights = len(all_post_dates)
night_stores = stores[stores["night_enabled"] == True]
n_night_stores_total = len(night_stores)
total_night_store_cost = n_night_stores_total * n_post_nights * night_store_daily

print(f"Post-launch days/nights: {n_post_nights} | Night-enabled stores: {n_night_stores_total}")
print(f"Total Night Store Fixed Cost since launch: INR {total_night_store_cost:,.2f}\n")

# ==========================================
# 3. THE 12 BUSINESS QUESTIONS (M3)
# ==========================================
print("=== M3: ANSWERS TO ALL 12 BUSINESS QUESTIONS ===")

q1 = len(delivered)
print(f"Q1. Cleaned delivered orders (all 16 weeks): {q1:,}")

q2 = post.groupby("city")["net_gmv"].sum().sort_values(ascending=False)
print("\nQ2. Net GMV by city since launch (ranked):")
for city, val in q2.items():
    print(f"   - {city}: INR {val:,.2f}")

q3 = (post["is_night"].mean()) * 100
print(f"\nQ3. Share of orders since launch that are night orders: {q3:.2f}%")

q4_night = post[post["is_night"]]["gmv"].mean()
q4_day = post[~post["is_night"]]["gmv"].mean()
print(f"\nQ4. AOV (GMV) since launch -> Night: INR {q4_night:,.2f} | Day: INR {q4_day:,.2f}")

post["on_time"] = post["delivered_minutes"] <= post["promised_minutes"]
q5_night = post[post["is_night"]]["on_time"].mean() * 100
q5_day = post[~post["is_night"]]["on_time"].mean() * 100
print(f"\nQ5. On-time % since launch -> Night: {q5_night:.2f}% | Day: {q5_day:.2f}%")

post_night = post[post["is_night"]]
post_day = post[~post["is_night"]]

night_cm_total = post_night["contrib_before_store"].sum() - total_night_store_cost
q6_night = night_cm_total / len(post_night)
q6_day = post_day["contrib_before_store"].mean()
print(f"\nQ6. Contribution margin per order since launch -> Night: INR {q6_night:,.2f} | Day: INR {q6_day:,.2f}")

city_night_orders = post_night.groupby("city").agg(
    orders=("order_id", "count"),
    cm_before_store=("contrib_before_store", "sum")
)
city_night_stores = night_stores.groupby("city")["store_id"].count().rename("n_stores")
city_ue = city_night_orders.join(city_night_stores)
city_ue["store_cost"] = city_ue["n_stores"] * n_post_nights * night_store_daily
city_ue["net_cm"] = city_ue["cm_before_store"] - city_ue["store_cost"]
city_ue["cm_per_order"] = city_ue["net_cm"] / city_ue["orders"]
city_ue = city_ue.sort_values("cm_per_order")
print("\nQ7. Night Contribution Margin per order by city (lowest to highest):")
for city, row in city_ue.iterrows():
    print(f"   - {city}: INR {row['cm_per_order']:,.2f} (Orders: {int(row['orders']):,})")
print(f"   => Most negative city: {city_ue.index[0]} (INR {city_ue['cm_per_order'].iloc[0]:,.2f}/order)")

night_cust_counts = post_night.groupby("customer_id")["order_id"].count()
q8 = (night_cust_counts >= 2).mean() * 100
print(f"\nQ8. Night repeat rate (2+ night orders since launch): {q8:.2f}%")

q9_night = (post_night["refunded_gmv"].sum() / post_night["gmv"].sum()) * 100
q9_day = (post_day["refunded_gmv"].sum() / post_day["gmv"].sum()) * 100
print(f"\nQ9. Refund rate since launch -> Night: {q9_night:.2f}% | Day: {q9_day:.2f}%")

print(f"\nQ10. Duplicate order rows removed: {total_dups_removed:,}")
print(f"Q11. Raw rows stamped in UTC: {n_utc_raw:,}")

exp_users = exp.copy()
user_night_orders = post_night.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_cm_var=("contrib_before_store", "sum")
)
exp_df = exp_users.merge(user_night_orders, on="customer_id", how="left").fillna(0)
exp_df["converted"] = (exp_df["night_orders"] > 0).astype(int)

ctrl = exp_df[exp_df["experiment_group"] == "control"]
treat = exp_df[exp_df["experiment_group"] == "free_delivery"]

ctrl_rate = ctrl["night_orders"].mean()
treat_rate = treat["night_orders"].mean()
lift_pct = ((treat_rate - ctrl_rate) / ctrl_rate) * 100
t_stat, p_val = stats.ttest_ind(treat["night_orders"], ctrl["night_orders"], equal_var=False)

diff = treat_rate - ctrl_rate
se = np.sqrt(treat["night_orders"].var()/len(treat) + ctrl["night_orders"].var()/len(ctrl))
ci_low, ci_high = diff - 1.96*se, diff + 1.96*se

print(f"\nQ12. Experiment Night Orders per Assigned User:")
print(f"   - Free Delivery (n={len(treat):,}): {treat_rate:.4f}")
print(f"   - Control       (n={len(ctrl):,}): {ctrl_rate:.4f}")
print(f"   - Lift: +{lift_pct:.2f}% (Diff: +{diff:.4f}, 95% CI: [{ci_low:.4f}, {ci_high:.4f}], p={p_val:.4e})")

# ==========================================
# 4. M4: FULL EXPERIMENT & NOVELTY EFFECT
# ==========================================
print("\n=== M4: EXPERIMENT READOUT & WEEKLY NOVELTY CHECK ===")
exp_full = exp_users.merge(customers[["customer_id", "city"]], on="customer_id", how="left")
print("Randomization Balance by City (%):")
print(pd.crosstab(exp_full["city"], exp_full["experiment_group"], normalize="columns").round(4) * 100)

for grp_name, grp_df in [("Control", ctrl), ("Free Delivery", treat)]:
    conv = grp_df["converted"].mean() * 100
