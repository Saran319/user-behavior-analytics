# 📈 User Behavior & Revenue Analytics Dashboard

> **Product analytics dashboard tracking engagement, retention, and revenue KPIs across 50,000+ user records with cohort-based drop-off analysis**

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python) ![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi) ![Pandas](https://img.shields.io/badge/Pandas-2.2-150458?logo=pandas) ![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## 📌 Project Overview

This project delivers a full product analytics pipeline — from raw event logs to an interactive Power BI dashboard — enabling data-driven decisions for product and marketing teams.

| Dimension | Detail |
|---|---|
| **Users** | 50,000+ |
| **Events** | ~400,000 session records |
| **Time Period** | 2022 – 2024 |
| **Plans** | Free · Pro · Enterprise |
| **KPIs Tracked** | 8+ |

---

## 📊 KPIs Tracked

| # | KPI | Business Question Answered |
|---|-----|---------------------------|
| 1 | **Monthly Active Users (MAU)** | How is our user base growing? |
| 2 | **Daily Active Users (DAU)** | How engaged are users day-to-day? |
| 3 | **DAU / MAU Stickiness** | Are users coming back consistently? |
| 4 | **Month-1 Retention Rate** | Do users find value in the first month? |
| 5 | **Churn Rate** | How fast are we losing users? |
| 6 | **ARPU** | How much revenue does each user generate? |
| 7 | **MRR (Monthly Recurring Revenue)** | What is our predictable monthly revenue? |
| 8 | **Avg Session Duration** | How deeply do users engage per visit? |

---

## 🔁 Cohort Analysis

The core analytical technique used in this project is **cohort retention analysis** — grouping users by their signup month and tracking what percentage remain active in subsequent months.

```
Cohort  | M+0  | M+1  | M+2  | M+3  | M+6  | M+12
--------|------|------|------|------|------|------
2022-01 | 100% |  68% |  54% |  47% |  31% |  18%
2022-02 | 100% |  71% |  57% |  49% |  33% |  20%
  ...
```

**Key Insights from Cohort Analysis:**
- Largest user drop-off occurs between **Month 0 → Month 1** (~30% churn)
- Pro plan users show **2.3× higher retention** than Free plan users
- Referral-acquired users have the **highest long-term retention** of all channels

---

## 🗂️ Repository Structure

```
user-behavior-analytics/
├── data/
│   ├── users.csv              # User metadata (50k records)
│   └── events.csv             # Session event log (~400k records)
├── notebooks/
│   ├── 01_EDA.ipynb           # Exploratory data analysis
│   └── 02_cohort_analysis.ipynb  # Full cohort retention analysis
├── src/
│   └── analysis.py            # KPI computation & cohort engine
├── dashboards/
│   └── user_behavior_kpis.pbix  # Power BI dashboard
├── reports/
│   ├── cohort_retention_heatmap.png
│   ├── mrr_by_plan.png
│   └── kpi_summary.csv
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Usage

```bash
# 1. Clone the repository
git clone https://github.com/lakshithsaran/user-behavior-analytics.git
cd user-behavior-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate data & run full analysis
python src/analysis.py

# 4. Explore notebooks
jupyter notebook notebooks/01_EDA.ipynb
jupyter notebook notebooks/02_cohort_analysis.ipynb
```

---

## 🖥️ Power BI Dashboard

**Dashboard pages:**
1. **Overview** — MAU/DAU trend, MRR, churn rate summary cards
2. **Cohort Retention** — Interactive heatmap with cohort filters
3. **Revenue Analysis** — ARPU, MRR by plan, revenue trends
4. **Engagement** — Session duration distributions, feature usage
5. **Drop-off Funnel** — Signup → Activation → Retention → Revenue

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python (Pandas, NumPy) | Data wrangling, cohort logic |
| Matplotlib / Seaborn | Static charts |
| Power BI (DAX) | Interactive dashboard |
| Jupyter Notebook | Analysis & documentation |

---

## 👤 Author

**Lakshithsaran Balakumar Tamilarasi**  
MSc Data Science & Analytics — EPITA, Paris  
📧 lakshith7125@gmail.com | [LinkedIn](#) | [GitHub](#)
