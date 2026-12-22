# MEMORANDUM
**To:** Chief Financial Officer, Zippto  
**From:** Data Analytics  
**Date:** December 22, 2026  
**Subject:** Night Owl (00:00–04:00 IST) Profitability & Free-Delivery Experiment Recommendation  

## Executive Decision
**Do NOT roll out blanket free night delivery; immediately sunset the ₹0 delivery fee promo, pause overnight operations in Hyderabad and Gurugram, and restrict 00:00–04:00 IST operations to high-density Bengaluru and Mumbai stores with a ₹499 minimum order value (MOV) for free delivery.**

## Three Pieces of Evidence
1. **Structural Unit Economics Deficit:** Post-launch (Weeks 9–16), night orders lose **-₹24.36 per order** in contribution margin compared to **+₹94.88 per order** during daytime hours. High late-night rider payouts (**₹58/order** vs. **₹34/order** daytime) combined with **₹2,300/store-night** fixed dark-store overhead (**₹2,060,800** across 16 stores × 56 nights) overwhelm the 22% product gross margin on a lower **₹475.00** night AOV (vs. **₹575.30** day AOV).
2. **Severe City-Level Divergence:** Night profitability varies by more than ₹50/order across cities. **Hyderabad (-₹54.67/order across 5,061 orders)** and **Gurugram (-₹53.49/order across 5,239 orders)** lack sufficient order density per dark store to amortize the ₹2,300 nightly fixed cost, whereas **Bengaluru (-₹4.69/order across 18,870 orders)** and **Mumbai (-₹12.34/order across 8,973 orders)** are within ₹5–₹12 of break-even.
3. **Free-Delivery Experiment Was Margin-Destructive & Purely Novelty-Driven:** Across 42,000 assigned users, waiving the ₹25 night delivery fee lifted cumulative night orders by **+14.85%** (**0.7467** vs. **0.6501** orders/user, 95% CI: `[+0.0670, +0.1262]`, *p* = 1.66e-10). However, weekly cohort tracking exposes a sharp **novelty decay**: lift spiked to **+36.57%** in Week 9 and **+27.19%** in Week 10, but eroded steadily to **-0.03%** (`1,777` vs. `1,781` orders) by Week 16. Because conversion barely shifted (**21.53%** vs. **21.18%**) and AOV remained flat (**₹475.54** vs. **₹474.54**), waiving the delivery fee reduced variable contribution margin per user by **33%** (**₹25.71** vs. **₹38.44** in control).

## Key Risks & Mitigations
* **Top-Line Volume Contraction in Tier-1 Cities:** Reinstating the ₹25 delivery fee may temporarily soften Bengaluru/Mumbai night order volume. *Mitigation:* Offer conditional free delivery only on baskets **≥ ₹499** (where 22% product margin ≥ ₹109.78 covers the ₹58 rider + ₹7 packaging cost) and test a ₹15–₹20 tiered fee on smaller baskets.
* **Dark-Store Fixed Cost Drag on Low-Volume Nights:** Operating 4 night-enabled stores per city burns ₹9,200/city/night regardless of order volume. *Mitigation:* Consolidate overnight coverage in Bengaluru and Mumbai to the top 2–3 stores per city and pause overnight shifts in Hyderabad and Gurugram until organic daytime density supports late-night spillover.
* **Elevated Night Refund Rate:** Night orders exhibit a **2.72% refund rate** (50% higher than the **1.81%** daytime rate) despite **80.31%** on-time SLA performance. *Mitigation:* Audit night SKU availability and cold-chain/packaging quality on top-refunded items to recover ~₹4–₹5/order in leaked margin.

---

## AI Judgment Log (Requirement M7)
* **Where AI Helped:** Accelerated data cleaning pipeline construction (standardizing 102,224 UTC `'Z'` timestamps to IST and mapping 100,969 messy city spellings), statistical testing (Welch's *t*-test + weekly novelty cohort decomposition), and interactive Streamlit dashboard prototyping.
* **How I Verified It:** Audited row counts at every funnel stage (`340,249` raw -> `336,547` deduplicated -> `335,647` non-test -> `316,981` delivered) and cross-checked exact column names (`experiment_group`) and per-order margin math against `cost_sheet.json`, `cost_rider_by_hour.csv`, and `stores.csv`.
* **Where AI Was Wrong (Caught & Corrected):** Early AI-generated logic calculated night store fixed costs by counting distinct `(store_id, date)` pairs present in the `orders` table, which omitted `night_enabled = True` stores on nights with zero orders. Corrected by building a complete Cartesian product of `16 night-enabled stores × 56 post-launch nights = 896 store-nights` (`₹2,060,800`) directly from `stores.csv`.
