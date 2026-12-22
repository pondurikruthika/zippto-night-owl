# Zippto Night Owl: Unit Economics & Experiment Analysis

End-to-end data cleaning, unit economics modeling, A/B experiment readout, and executive recommendation evaluating Zippto's **00:00–04:00 IST Night Owl** delivery expansion across Bengaluru, Mumbai, Gurugram, and Hyderabad.

---

## Repository Structure
- `run_analysis.py` — Reproducible data cleaning pipeline, unit economics model, all 12 business questions, A/B experiment stats, and Day-7 demand forecast (`M1–M4`, `Bonus`).
- `app.py` — Interactive Streamlit dashboard with filters for city, hour band, week, and experiment group (`M5`).
- `CFO_MEMO.md` — 1-page executive recommendation memo and AI judgment log (`M6`, `M7`).
- `data/` — Cleaned parquet dataset (`cleaned_delivered.parquet`) and reference tables (`stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_sheet.json`, `cost_rider_by_hour.csv`).

---

## M1: Data Quality & Cleaning Summary

| Pipeline Step | Action Taken | Rows Affected | Remaining Rows |
| :--- | :--- | ---: | ---: |
| **Raw `orders.csv`** | Loaded raw order log | — | **340,249** |
| **1. Deduplication** | Removed exact duplicate rows and duplicate `order_id`s | -3,702 | **336,547** |
| **2. Test Filtering** | Excluded internal test orders (`is_test == True`) | -900 | **335,647** |
| **3. City Standardization** | Normalized `BLR`/`Bangalore`/`bengaluru `, `Bombay`, `Gurgaon`, `Hyd` | 100,969 fixed | **335,647** |
| **4. Timezone Alignment** | Converted `legacy_pos` UTC (`Z`) timestamps to IST (`+05:30`) | 102,224 converted | **335,647** |
| **5. Refund Linking** | Linked `-R` negative-GMV refund rows to parent orders | 10,005 separated | **325,642** |
| **6. Status Filtering** | Excluded `CANCELLED` orders to isolate completed deliveries | -8,661 | **316,981** |

---

## M2: Unit Economics Formula
- **Net GMV** = `gmv - refunded_gmv` (linked via `-R` refund records)
- **Net Revenue** = `0.22 × (Net GMV - discount) + delivery_fee`
- **Variable Cost** = `rider_cost_per_order (by IST hour) + Rs.7.00 packaging`
- **Fixed Night Store Cost** = `Rs.2,300 × 16 night-enabled stores × 56 post-launch nights = Rs.2,060,800` *(includes all night-enabled store-nights, even with 0 orders)*

---

## M3: Answers to All 12 Business Questions

| # | Business Question | Exact Answer |
| :--- | :--- | :--- |
| **Q1** | Delivered orders after cleaning (all 16 weeks) | **316,981** |
| **Q2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** Rs.32,123,771.74<br>**2. Mumbai:** Rs.29,164,027.49<br>**3. Gurugram:** Rs.17,017,372.66<br>**4. Hyderabad:** Rs.16,815,852.52 |
| **Q3** | Share of orders since launch that are night orders | **16.80%** |
| **Q4** | Average order value (GMV) since launch | **Night:** Rs.475.00 \| **Day:** Rs.575.30 |
| **Q5** | On-time % since launch | **Night:** 80.31% \| **Day:** 66.58% |
| **Q6** | Contribution margin per order since launch | **Night:** -Rs.24.36 \| **Day:** Rs.94.88 |
| **Q7** | City with most negative contribution margin per night order | **Hyderabad (-Rs.54.67/order)** *(Gurugram: -Rs.53.49, Mumbai: -Rs.12.34, Bengaluru: -Rs.4.69)* |
| **Q8** | Night repeat rate (2+ night orders since launch) | **85.72%** |
| **Q9** | Refund rate since launch | **Night:** 2.72% \| **Day:** 1.81% |
| **Q10** | Duplicate order rows removed | **3,702** |
| **Q11** | Raw rows stamped in UTC | **102,224** |
| **Q12** | Experiment night orders per assigned user & % lift | **Free Delivery:** 0.7467 vs. **Control:** 0.6501 (**+14.85% lift**, 95% CI: `[+0.0670, +0.1262]`, p = 1.66e-10) |

---

## M4: Experiment Readout & Weekly Novelty Decay
- **Randomization Check:** City distribution is balanced across Control and Free Delivery (`Bengaluru ~34.2%`, `Mumbai ~30.1%`, `Gurugram ~17.9%`, `Hyderabad ~17.8%`).
- **Conversion & Margin Impact:** Conversion barely shifted (**21.53%** vs. **21.18%**) and AOV remained flat (**Rs.475.54** vs. **Rs.474.54**), reducing variable contribution margin per assigned user by **-33%** (**Rs.25.71** vs. **Rs.38.44** in Control).
- **Weekly Lift Decay (Weeks 9–16):** **W9:** +36.57% → **W10:** +27.19% → **W11:** +12.85% → **W12:** +14.42% → **W13:** +10.19% → **W14:** +12.51% → **W15:** +7.47% → **W16:** -0.03%.

---

## Bonus: Day-7 4-Week Night Demand Forecast
- **Day-7 Run-Rate Forecast (Weeks 9–12):** `15,784 orders` (`563.7 orders/day × 28 days`)
- **Actual Weeks 9–12 Night Orders:** `17,916 orders` (**-11.9% forecast error** due to Week 9 ramp-up awareness).
