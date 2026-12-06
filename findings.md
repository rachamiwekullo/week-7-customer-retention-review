# Otieno Wholesale Supplies — August–September 2026 Revenue & Churn Charts

Visual summary of customer retention, monthly revenue mix, county performance, and buyer concentration for **Otieno Wholesale Supplies** (`2026-08-01` to `2026-09-30`). Customer names in this report and its charts are anonymized as `Customer 001`, `Customer 002`, etc.; the original source workbook is unchanged.

---

## Executive Findings by Chart

| # | Chart | Headline | Evidence | So what |
| :- | :--- | :--- | :--- | :--- |
| **1** | [At-risk customers](charts/1_at_risk_customers.png) | 11 customers are slipping away, costing KES 1.38M a month | 8 placed no September order; 3 cut spend by more than half (August spend fell from KES 1.50M to KES 0.12M) | Call the 8 lapsed accounts this week, starting with the largest (*Customer 012* and *Customer 007*) |
| **2** | [Monthly revenue mix](charts/2_monthly_status_mix.png) | Headline stability (-2.5%) hides severe underlying churn | Active customer growth (+KES 1.23M) offset KES 1.38M lost from Lapsed and Declining accounts | Do not treat September's flat top line as healthy—track retention separately from total sales |
| **3** | [County revenue change](charts/3_county_revenue_change.png) | Regional markets are contracting while Nairobi and Kisumu expand | Machakos (-KES 246.9K), Nakuru (-KES 239.3K), Bungoma (-KES 192.5K), and Mombasa (-KES 174K) fell, with Mombasa holding the highest at-risk August spend (KES 370,900) | Prioritize field visits and logistics checks in Mombasa and key upcountry towns to recover a major share of the at-risk revenue |
| **4** | [Top customer concentration](charts/4_top_customer_concentration.png) | September looked flat only because three accounts grew | Top 3 customers (*Customer 005*, *Customer 003*, *Customer 022*) hold 62% of September revenue | Losing one of them would hurt more than all 11 at-risk accounts together—assign dedicated account check-ins to protect them |

---

## Visual Overview

### 1. At-risk customers

[![At-risk customers ranked by August revenue](charts/1_at_risk_customers.png)](charts/1_at_risk_customers.png)

Ranks the 11 lapsed (dark red) and declining (light red) customers by their August revenue (KES 1.50M total). Select the image to open the full-size chart.

### 2. Monthly revenue mix by customer status

[![August and September revenue by customer status](charts/2_monthly_status_mix.png)](charts/2_monthly_status_mix.png)

Compares August (KES 5.88M) and September (KES 5.73M), stacked by `Active`, `Declining`, and `Lapsed` buyer segments. Select the image to open the full-size chart.

### 3. Net revenue change by county

[![Net revenue change by county from August to September](charts/3_county_revenue_change.png)](charts/3_county_revenue_change.png)

Shows net August-to-September revenue contraction (red) versus expansion (green) across counties. Select the image to open the full-size chart.

### 4. Top buyers' share of September revenue

[![Top six buyers' September revenue, highlighting the top three](charts/4_top_customer_concentration.png)](charts/4_top_customer_concentration.png)

Highlights the top 6 September accounts, distinguishing the top 3 buyers (62% share) in dark blue. Select the image to open the full-size chart.

---

## Project Structure

```text
.
├── charts/
│   ├── 1_at_risk_customers.png
│   ├── 2_monthly_status_mix.png
│   ├── 3_county_revenue_change.png
│   └── 4_top_customer_concentration.png
└── findings.md
```

---

## Analytical Caveat

* **Two-month scope:** Analysis covers August and September 2026 only (`174` cleaned orders across `29` active customers, net revenue `KES 11,608,650`). Seasonal ordering patterns cannot be ruled out from a two-month window.