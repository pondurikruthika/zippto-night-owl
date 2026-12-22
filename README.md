# 🦉 Zippto Night Owl: Unit Economics & Experiment Analysis

End-to-end data cleaning, unit economics modeling, A/B experiment readout, and executive recommendation evaluating Zippto's **00:00–04:00 IST Night Owl** delivery expansion across Bengaluru, Mumbai, Gurugram, and Hyderabad.

---

## 📁 Repository Structure
```text
zippto-night-owl/
├── data/
│   ├── cleaned_delivered.parquet   # Cleaned 316,981 delivered orders (IST standardized)
│   ├── stores.csv                  # 28 dark stores (16 night-enabled)
│   ├── riders.csv                  # 240 riders across 4 cities
│   ├── experiment_assignment.csv   # 42,000 users assigned to control vs. free_delivery
│   ├── cost_sheet.json             # Gross margin (22%), packaging (₹7), night store cost (₹2,300/night)
│   └── cost_rider_by_hour.csv      # Hourly rider payout schedule (₹34 day vs. ₹58 night)
├── run_analysis.py                 # M1–M4 & Bonus reproducible Python pipeline
├── app.py                          # M5 live interactive Streamlit dashboard
├── CFO_MEMO.md                     # M6 1-page executive memo & M7 AI judgment log
└── requirements.txt                # Python dependencies
```

---

## 🧹 M1: Data Quality & Cleaning Pipeline
Before computing metrics, `run_analysis.py` resolves six data quality issues in `orders.csv`:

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

## 💰 M2: Unit Economics Formula
For every cleaned delivered order:
* **Net GMV** = `gmv - refunded_gmv` (via linked `-R` refund records)
* **Net Revenue** = `0.22 × (Net GMV - discount) + delivery_fee`
* **Variable Cost** = `rider_cost_per_order (by IST hour) + ₹7.00 packaging`
* **Fixed Night Store Cost** = `₹2,300 × 16 night-enabled stores × 56 post-launch nights = ₹2,060,800` *(calculated across all night-enabled store-nights from `stores.csv`, including zero-order store-nights)*

---

## 📊 M3: Answers to All 12 Business Questions

| # | Business Question | Exact Answer | Logic / Query Summary |
| :--- | :--- | :--- | :--- |
| **Q1** | Delivered orders after cleaning (all 16 weeks) | **316,981** | `orders[status == 'DELIVERED']` after deduplication & `is_test == False` |
| **Q2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** ₹32,123,771.74<br>**2. Mumbai:** ₹29,164,027.49<br>**3. Gurugram:** ₹17,017,372.66<br>**4. Hyderabad:** ₹16,815,852.52 | `post.groupby('city')['net_gmv'].sum()` for `created_at_ist >= '2026-09-28'` |
| **Q3** | Share of orders since launch that are night orders | **16.80%** | `mean(hour_ist BETWEEN 0 AND 3)` post-launch |
| **Q4** | Average order value (GMV) since launch | **Night:** ₹475.00 \| **Day:** ₹575.30 | `post.groupby('is_night')['gmv'].mean()` |
| **Q5** | On-time % since launch | **Night:** 80.31% \| **Day:** 66.58% | `mean(delivered_minutes <= promised_minutes)` post-launch |
| **Q6** | Contribution margin per order since launch | **Night:** -₹24.36 \| **Day:** ₹94.88 | `(SUM(net_rev - var_cost) - ₹2,060,800 fixed night store cost) / night_orders` |
| **Q7** | City with most negative night contribution margin/order | **Hyderabad (-₹54.67/order)**<br>*(Gurugram: -₹53.49, Mumbai: -₹12.34, Bengaluru: -₹4.69)* | City-level `(var_cm - 4 stores × 56 nights × ₹2,300) / city_night_orders` |
| **Q8** | Night repeat rate (2+ night orders since launch) | **85.72%** | `% of post-launch night customers with COUNT(order_id) >= 2` |
| **Q9** | Refund rate since launch | **Night:** 2.72% \| **Day:** 1.81% | `SUM(refunded_gmv) / SUM(gmv)` post-launch |
| **Q10** | Duplicate order rows removed | **3,702** | `orders_raw.duplicated().sum()` |
| **Q11** | Raw rows stamped in UTC | **102,224** | `orders_raw['created_at'].str.endswith('Z').sum()` |
| **Q12** | Experiment night orders per user & % lift | **Free Delivery:** 0.7467 \| **Control:** 0.6501<br>**Lift:** **+14.85%** *(95% CI: `[+0.0670, +0.1262]`, p = 1.66e-10)* | Welch's *t*-test across all 42,000 assigned users (`21,098` treatment vs. `20,902` control) |

---

## 🧪 M4: Experiment Readout & Novelty Effect Decay
* **Randomization Check:** City distribution is balanced across Control and Free Delivery (`Bengaluru ~34.2%`, `Mumbai ~30.1%`, `Gurugram ~17.9%`, `Hyderabad ~17.8%`).
* **Unit Economics Impact:** Conversion barely shifted (**21.53%** vs. **21.18%**) and AOV stayed flat (**₹475.54** vs. **₹474.54**), causing variable contribution margin per assigned user to drop **-33%** (**₹25.71** vs. **₹38.44** in Control) due to the ₹25 delivery fee subsidy.
* **Weekly Novelty Effect (Weeks 9–16):** Treatment lift decayed from **+36.57%** in Week 9 down to **-0.03%** in Week 16:
  * **W9:** +36.57% | **W10:** +27.19% | **W11:** +12.85% | **W12:** +14.42% | **W13:** +10.19% | **W14:** +12.51% | **W15:** +7.47% | **W16:** -0.03%

---

## 📈 Bonus: Day-7 4-Week Night Demand Forecast
* **Day-7 Run-Rate Forecast (Weeks 9–12):** `15,784 orders` (`563.7 orders/day × 28 days`)
* **Actual Weeks 9–12 Night Orders:** `17,916 orders` (**-11.9% forecast error**, driven by Week 9 ramp-up awareness in Weeks 10–12).
