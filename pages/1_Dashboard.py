import sys
import os
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import get_all_policies
from src.analytics import summary_stats, by_category, by_status, overdue_policies, upcoming_reviews

st.set_page_config(page_title="Dashboard — Policy Tracker", page_icon="📊", layout="wide")
st.title("📊 Compliance Dashboard")

policies = get_all_policies()
stats = summary_stats(policies)

# KPI row
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Policies", stats["total"])
col2.metric("Active", stats["active"])
col3.metric("Overdue", stats["overdue"], delta=f"-{stats['overdue_pct']}%" if stats["overdue"] else None,
            delta_color="inverse")
col4.metric("Expiring Soon", stats["expiring_soon"])
col5.metric("Currently Compliant", stats["current"], delta=f"{stats['current_pct']}%")

st.markdown("---")

# Alerts
overdue = overdue_policies(policies)
if overdue:
    st.error(f"🚨 **{len(overdue)} overdue polic{'y' if len(overdue)==1 else 'ies'}** require immediate review:")
    for p in overdue:
        st.markdown(f"- **{p.policy_id}** — {p.title} *(owner: {p.owner}, overdue by {abs(p.days_until_review())} days)*")
    st.markdown("")

upcoming = upcoming_reviews(policies, days=30)
if upcoming:
    st.warning(f"⚠️ **{len(upcoming)} polic{'y' if len(upcoming)==1 else 'ies'} due for review within 30 days:**")
    for p in upcoming:
        st.markdown(f"- **{p.policy_id}** — {p.title} *(due: {p.next_review_date}, owner: {p.owner})*")
    st.markdown("")

if not overdue and not upcoming:
    st.success("✅ All active policies are current — no immediate action required.")

st.markdown("---")

# Charts
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Policies by Category")
    cat_data = by_category(policies)
    if cat_data:
        import pandas as pd
        df_cat = pd.DataFrame(list(cat_data.items()), columns=["Category", "Count"])
        df_cat = df_cat.sort_values("Count", ascending=True)
        st.bar_chart(df_cat.set_index("Category"))

with col_b:
    st.subheader("Compliance Status Breakdown")
    status_data = by_status(policies)
    if status_data:
        import pandas as pd
        df_st = pd.DataFrame(list(status_data.items()), columns=["Status", "Count"])
        st.bar_chart(df_st.set_index("Status"))

st.markdown("---")

# Upcoming review table
st.subheader("Upcoming Reviews (Next 60 Days)")
upcoming_60 = upcoming_reviews(policies, days=60)
if upcoming_60:
    import pandas as pd
    rows = [p.to_dict() for p in upcoming_60]
    df = pd.DataFrame(rows)[["policy_id", "title", "category", "owner", "next_review_date", "days_until_review"]]
    df.columns = ["ID", "Title", "Category", "Owner", "Review Date", "Days Left"]
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No policies due for review in the next 60 days.")
