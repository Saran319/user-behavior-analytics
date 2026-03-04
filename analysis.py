"""
User Behavior & Revenue Analytics — Core Module
================================================
Product analytics dashboard tracking 8+ KPIs including user engagement,
retention rate, and revenue metrics across 50,000+ user records.
Uses cohort analysis to identify drop-off patterns and support
product and marketing decisions.

Author: Lakshithsaran Balakumar Tamilarasi
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import timedelta

DATA_DIR = Path("../data")
REPORTS_DIR = Path("../reports")
REPORTS_DIR.mkdir(exist_ok=True)


# ──────────────────────────────────────────────
# Data Generation
# ──────────────────────────────────────────────
def generate_user_data(n_users: int = 50000, seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generate realistic user behaviour and revenue event data.

    Returns
    -------
    users : pd.DataFrame
        One row per user with demographic and account metadata.
    events : pd.DataFrame
        Session-level event log (login, purchase, churn marker, etc.)
    """
    np.random.seed(seed)

    signup_dates = pd.to_datetime("2022-01-01") + pd.to_timedelta(
        np.random.exponential(scale=400, size=n_users).astype(int), unit="D"
    )
    signup_dates = signup_dates.clip(upper=pd.Timestamp("2024-12-31"))

    plan_probs = [0.50, 0.30, 0.20]
    plans = np.random.choice(["Free", "Pro", "Enterprise"], size=n_users, p=plan_probs)
    plan_revenue = {"Free": 0, "Pro": 29, "Enterprise": 99}

    users = pd.DataFrame({
        "user_id": [f"USR{i:06d}" for i in range(n_users)],
        "signup_date": signup_dates,
        "plan": plans,
        "monthly_revenue": [plan_revenue[p] + np.random.uniform(-5, 5) for p in plans],
        "country": np.random.choice(
            ["France", "Germany", "UK", "USA", "Spain", "Italy"],
            size=n_users, p=[0.30, 0.20, 0.18, 0.15, 0.10, 0.07]
        ),
        "age_group": np.random.choice(
            ["18-24", "25-34", "35-44", "45-54", "55+"],
            size=n_users, p=[0.18, 0.35, 0.25, 0.14, 0.08]
        ),
        "acquisition_channel": np.random.choice(
            ["Organic", "Paid Search", "Referral", "Social", "Email"],
            size=n_users, p=[0.35, 0.25, 0.20, 0.12, 0.08]
        ),
        "churned": np.random.choice([True, False], size=n_users, p=[0.22, 0.78]),
    })

    # Generate events (2–15 sessions per user)
    event_rows = []
    for _, user in users.iterrows():
        n_sessions = np.random.randint(2, 16)
        for s in range(n_sessions):
            event_date = user["signup_date"] + timedelta(days=int(np.random.exponential(60)))
            event_rows.append({
                "user_id": user["user_id"],
                "event_date": event_date,
                "event_type": np.random.choice(
                    ["login", "page_view", "purchase", "feature_use", "support_ticket"],
                    p=[0.40, 0.30, 0.15, 0.10, 0.05]
                ),
                "session_duration_min": max(1, np.random.exponential(12)),
                "revenue": np.random.uniform(10, 200) if np.random.random() < 0.15 else 0,
            })

    events = pd.DataFrame(event_rows)
    events["event_date"] = pd.to_datetime(events["event_date"]).clip(upper=pd.Timestamp("2024-12-31"))

    return users, events


# ──────────────────────────────────────────────
# KPI Calculations
# ──────────────────────────────────────────────
def calculate_kpis(users: pd.DataFrame, events: pd.DataFrame) -> dict:
    """
    Compute the 8 product analytics KPIs.

    KPIs
    ----
    1.  Monthly Active Users (MAU)
    2.  Daily Active Users (DAU)
    3.  DAU / MAU Ratio (Stickiness)
    4.  Retention Rate (Month 1)
    5.  Churn Rate
    6.  Average Revenue Per User (ARPU)
    7.  Total MRR (Monthly Recurring Revenue)
    8.  Avg Session Duration
    """
    kpis = {}

    # 1 & 2. MAU / DAU
    events["month"] = events["event_date"].dt.to_period("M")
    events["day"] = events["event_date"].dt.date
    kpis["mau"] = events.groupby("month")["user_id"].nunique().rename("MAU")
    kpis["dau"] = events.groupby("day")["user_id"].nunique().rename("DAU")

    # 3. Stickiness (DAU/MAU)
    avg_dau = kpis["dau"].mean()
    avg_mau = kpis["mau"].mean()
    kpis["stickiness"] = round((avg_dau / avg_mau) * 100, 1)

    # 4. Month-1 Retention
    users_copy = users.copy()
    users_copy["signup_month"] = users_copy["signup_date"].dt.to_period("M")
    first_event = events.groupby("user_id")["event_date"].min().reset_index()
    first_event.columns = ["user_id", "first_event_date"]
    merged = users_copy.merge(first_event, on="user_id")

    # Active in month after signup
    merged["active_month1"] = (
        merged["first_event_date"] >= merged["signup_date"] + timedelta(days=28)
    )
    kpis["retention_m1"] = round(merged["active_month1"].mean() * 100, 1)

    # 5. Churn Rate
    kpis["churn_rate"] = round(users["churned"].mean() * 100, 1)

    # 6. ARPU
    kpis["arpu"] = round(
        events[events["revenue"] > 0]["revenue"].sum() / len(users), 2
    )

    # 7. MRR
    kpis["mrr"] = round(users[~users["churned"]]["monthly_revenue"].sum(), 0)

    # 8. Avg Session Duration
    kpis["avg_session_min"] = round(events["session_duration_min"].mean(), 1)

    return kpis


# ──────────────────────────────────────────────
# Cohort Analysis
# ──────────────────────────────────────────────
def cohort_retention_matrix(users: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """
    Build a monthly cohort retention matrix.

    Returns
    -------
    pd.DataFrame
        Pivot table where rows = signup cohort month,
        columns = months since signup (0, 1, 2, …),
        values = retention % relative to cohort size.
    """
    users_c = users[["user_id", "signup_date"]].copy()
    users_c["cohort"] = users_c["signup_date"].dt.to_period("M")

    events_c = events[["user_id", "event_date"]].copy()
    events_c["event_month"] = events_c["event_date"].dt.to_period("M")

    merged = events_c.merge(users_c, on="user_id")
    merged["months_since_signup"] = (
        merged["event_month"] - merged["cohort"]
    ).apply(lambda x: x.n)

    cohort_data = merged[merged["months_since_signup"] >= 0].copy()
    cohort_counts = (
        cohort_data.groupby(["cohort", "months_since_signup"])["user_id"]
        .nunique()
        .unstack(fill_value=0)
    )

    # Normalise to cohort size at month 0
    cohort_size = cohort_counts[0]
    retention = cohort_counts.divide(cohort_size, axis=0).round(3) * 100

    return retention


def plot_cohort_heatmap(retention: pd.DataFrame, save: bool = True):
    """Plot cohort retention heatmap."""
    fig, ax = plt.subplots(figsize=(16, 8))
    display = retention.iloc[:, :12]  # first 12 months
    sns.heatmap(
        display, annot=True, fmt=".0f", cmap="RdYlGn",
        vmin=0, vmax=100, linewidths=0.4, ax=ax,
        cbar_kws={"label": "Retention (%)"}
    )
    ax.set_title("Monthly Cohort Retention Matrix", fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Months Since Signup", fontsize=12)
    ax.set_ylabel("Signup Cohort", fontsize=12)
    plt.tight_layout()
    if save:
        fig.savefig(REPORTS_DIR / "cohort_retention_heatmap.png", dpi=150)
    return fig


def plot_revenue_by_plan(users: pd.DataFrame, save: bool = True):
    """Stacked bar chart of MRR by plan type."""
    mrr_by_plan = (
        users[~users["churned"]]
        .groupby("plan")["monthly_revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = {"Enterprise": "#1a237e", "Pro": "#1976d2", "Free": "#90caf9"}
    bars = ax.bar(mrr_by_plan.index, mrr_by_plan.values,
                  color=[colors.get(p, "grey") for p in mrr_by_plan.index],
                  edgecolor="white")
    ax.set_title("Monthly Recurring Revenue by Plan", fontsize=14, fontweight="bold")
    ax.set_ylabel("MRR (€)")
    for bar, val in zip(bars, mrr_by_plan.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
                f"€{val:,.0f}", ha="center", fontsize=10)
    plt.tight_layout()
    if save:
        fig.savefig(REPORTS_DIR / "mrr_by_plan.png", dpi=150)
    return fig


# ──────────────────────────────────────────────
# Entry Point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("👥 Generating user dataset...")
    users, events = generate_user_data(n_users=50000)
    users.to_csv(DATA_DIR / "users.csv", index=False)
    events.to_csv(DATA_DIR / "events.csv", index=False)
    print(f"   {len(users):,} users | {len(events):,} events")

    print("\n📊 Computing KPIs...")
    kpis = calculate_kpis(users, events)
    print(f"   Stickiness (DAU/MAU) : {kpis['stickiness']}%")
    print(f"   M1 Retention Rate    : {kpis['retention_m1']}%")
    print(f"   Churn Rate           : {kpis['churn_rate']}%")
    print(f"   ARPU                 : €{kpis['arpu']}")
    print(f"   MRR                  : €{kpis['mrr']:,.0f}")
    print(f"   Avg Session Duration : {kpis['avg_session_min']} min")

    print("\n🔁 Building cohort retention matrix...")
    retention = cohort_retention_matrix(users, events)
    plot_cohort_heatmap(retention)
    plot_revenue_by_plan(users)

    print("\n✅ Done. Check /reports for outputs.")
