import sys
import os
from datetime import date, timedelta

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import get_all_policies, get_policy, update_policy, add_review, get_review_history
from src.models import REVIEW_CYCLES

st.set_page_config(page_title="Review — Policy Tracker", page_icon="🔍", layout="wide")
st.title("🔍 Policy Review")

policies = get_all_policies()
active_policies = [p for p in policies if p.status in ("Active", "Under Review")]

if not active_policies:
    st.info("No active policies to review.")
    st.stop()

col1, col2 = st.columns([3, 7])

with col1:
    st.subheader("Select Policy")
    filter_overdue = st.checkbox("Show overdue only", value=False)
    display_list = [p for p in active_policies if p.is_overdue()] if filter_overdue else active_policies
    selected_id = st.selectbox(
        "Policy",
        [p.policy_id for p in display_list],
        format_func=lambda pid: f"{pid} — {next(p.title for p in display_list if p.policy_id == pid)}",
    )

with col2:
    p = get_policy(selected_id)
    if p:
        comp = p.compliance_status()
        color_map = {"Overdue": "🔴", "Expiring Soon": "🟡", "Current": "🟢"}
        st.subheader(f"{color_map.get(comp, '⚪')} {p.title}")
        st.markdown(
            f"**ID:** {p.policy_id} | **Category:** {p.category} | **Owner:** {p.owner} | "
            f"**Version:** {p.version} | **Review Due:** {p.next_review_date} | "
            f"**Status:** {comp} ({abs(p.days_until_review())} days {'overdue' if p.is_overdue() else 'remaining'})"
        )
        if p.description:
            st.caption(p.description)

st.markdown("---")

if p:
    col_form, col_hist = st.columns([4, 5])

    with col_form:
        st.subheader("Record Review")
        with st.form("review_form"):
            reviewer = st.text_input("Reviewed By *", placeholder="Full name or role")
            outcome = st.selectbox("Outcome *", [
                "No Changes — Reaffirmed",
                "Minor Updates — Version Bumped",
                "Major Revision Required",
                "Escalated for Legal Review",
                "Archived",
            ])
            new_version = st.text_input("New Version (if updated)", placeholder=f"e.g. {p.version}")
            review_cycle = st.selectbox("Set Next Review Cycle", list(REVIEW_CYCLES.keys()), index=0)
            next_review = date.today() + timedelta(days=REVIEW_CYCLES[review_cycle])
            st.markdown(f"**Next review will be set to:** {next_review}")
            new_status = st.selectbox("Update Policy Status", ["Active", "Under Review", "Archived", "Expired"])
            notes = st.text_area("Notes", height=80, placeholder="Summarize key findings or changes...")
            submit = st.form_submit_button("Submit Review", type="primary")

        if submit:
            if not reviewer.strip():
                st.error("Reviewer name is required.")
            else:
                updated_version = new_version.strip() if new_version.strip() else p.version
                p.next_review_date = next_review
                p.status = new_status
                p.version = updated_version
                p.last_updated = date.today()
                update_policy(p)
                add_review(
                    policy_id=p.policy_id,
                    reviewed_by=reviewer.strip(),
                    outcome=outcome,
                    notes=notes.strip(),
                    new_version=updated_version,
                )
                st.success(f"Review recorded. Next review: **{next_review}**")
                st.rerun()

    with col_hist:
        st.subheader("Review History")
        history = get_review_history(p.policy_id)
        if history:
            import pandas as pd
            df = pd.DataFrame(history)[["review_date", "reviewed_by", "outcome", "new_version", "notes"]]
            df.columns = ["Date", "Reviewer", "Outcome", "Version", "Notes"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No review history for this policy.")
