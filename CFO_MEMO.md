# MEMORANDUM
To: Chief Financial Officer, Zippto
From: Data Analytics
Date: December 22, 2026
Subject: Night Owl (00:00-04:00 IST) Profitability & Free-Delivery Experiment Recommendation

## Executive Decision
Do NOT roll out blanket free night delivery; immediately sunset the Rs.0 delivery fee promo, pause overnight operations in Hyderabad and Gurugram, and restrict 00:00-04:00 IST operations to high-density Bengaluru and Mumbai stores with a Rs.499 minimum order value (MOV) for free delivery.

## Three Pieces of Evidence
1. Structural Unit Economics Deficit: Post-launch (Weeks 9-16), night orders lose -Rs.24.36 per order in contribution margin compared to +Rs.94.88 per order during daytime hours. High late-night rider payouts (Rs.58/order vs. Rs.34/order daytime) combined with Rs.2,300/store-night fixed dark-store overhead (Rs.2,060,800 across 16 stores x 56 nights) overwhelm the 22% product gross margin on a lower Rs.475.00 night AOV (vs. Rs.575.30 day AOV).
2. Severe City-Level Divergence: Night profitability varies by more than Rs.50/order across cities. Hyderabad (-Rs.54.67/order across 5,061 orders) and Gurugram (-Rs.53.49/order across 5,239 orders) lack sufficient order density per dark store to amortize the Rs.2,300 nightly fixed cost, whereas Bengaluru (-Rs.4.69/order across 18,870 orders) and Mumbai (-Rs.12.34/order across 8,973 orders) are within Rs.5-Rs.12 of break-even.
3. Free-Delivery Experiment Was Margin-Destructive & Purely Novelty-Driven: Across 42,000 assigned users, waiving the Rs.25 night delivery fee lifted cumulative night orders by +14.85% (0.7467 vs. 0.6501 orders/user, 95% CI: [+0.0670, +0.1262], p = 1.66e-10). However, weekly cohort tracking exposes a sharp novelty decay: lift spiked to +36.57% in Week 9 and +27.19% in Week 10, but eroded steadily to -0.03% (1,777 vs. 1,781 orders) by Week 16. Waiving the fee reduced variable contribution margin per user by 33% (Rs.25.71 vs. Rs.38.44 in control).

## Key Risks & Mitigations
- Top-Line Volume Contraction in Tier-1 Cities: Reinstating the Rs.25 delivery fee may soften Bengaluru/Mumbai volume. Mitigation: Offer conditional free delivery only on baskets >= Rs.499 (where 22% product margin >= Rs.109.78 covers the Rs.58 rider + Rs.7 packaging cost).
- Dark-Store Fixed Cost Drag: Operating 4 night-enabled stores per city burns Rs.9,200/city/night regardless of volume. Mitigation: Consolidate overnight coverage in Bengaluru and Mumbai to the top 2-3 stores per city and pause overnight shifts in Hyderabad and Gurugram.
- Elevated Night Refund Rate: Night orders exhibit a 2.72% refund rate (vs. 1.81% day). Mitigation: Audit night SKU availability and packaging quality to recover leaked margin.

## AI Judgment Log (M7)
- Where AI Helped: Accelerated data cleaning pipeline construction (standardizing 102,224 UTC 'Z' timestamps to IST and mapping 100,969 messy city spellings), Welch's t-test confidence intervals, and Streamlit dashboard prototyping.
- How I Verified It: Audited row counts at every funnel stage (340,249 raw -> 336,547 deduplicated -> 335,647 non-test -> 316,981 delivered) and validated exact column names and per-order margin math against cost_sheet.json and stores.csv.
- Where AI Was Wrong (Caught & Corrected): Initial AI logic counted distinct (store_id, date) pairs from orders to compute night store fixed costs, missing night_enabled = True stores on nights with zero orders. Corrected by computing 16 night-enabled stores x 56 post-launch nights = 896 store-nights (Rs.2,060,800) directly from stores.csv.
