import sys
import os
from datetime import date, timedelta

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import (
    get_all_policies, get_policy, insert_policy, update_policy,
    delete_policy, policy_id_exists, init_db,
)
from src.models import Policy, CATEGORIES, STATUS_OPTIONS, REVIEW_CYCLES

st.set_page_config(page_title="Policies — Policy Tracker", page_icon="📋", layout="wide")
st.title("📋 Policy Library")

init_db()
policies = get_all_policies()

tab_browse, tab_add, tab_edit = st.tabs(["Browse Policies", "Add Policy", "Edit / Delete"])

# ── BROWSE ────────────────────────────────────────────────────────────────────
with tab_browse:
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        cat_filter = st.selectbox("Filter by Category", ["All"] + CATEGORIES)
    with col_f2:
        status_filter = st.selectbox("Filter by Status", ["All", "Active", "Overdue", "Expiring Soon", "Current"])
    with col_f3:
        search = st.text_input("Search by title or ID")

    filtered = policies
    if cat_filter != "All":
        filtered = [p for p in filtered if p.category == cat_filter]
    if status_filter not in ("All",):
        filtered = [p for p in filtered if p.compliance_status() == status_filter or p.status == status_filter]
    if search:
        s = search.lower()
        filtered = [p for p in filtered if s in p.title.lower() or s in p.policy_id.lower()]

    st.caption(f"Showing {len(filtered)} of {len(policies)} policies")

    if filtered:
        import pandas as pd
        rows = [p.to_dict() for p in filtered]
        df = pd.DataFrame(rows)[[
            "policy_id", "title", "category", "owner", "version",
            "next_review_date", "compliance_status", "days_until_review", "regulatory_ref"
        ]]
        df.columns = ["ID", "Title", "Category", "Owner", "Ver", "Review Date", "Status", "Days Left", "Reg Ref"]
        st.dataframe(df, use_container_width=True, hide_index=True)

        selected_id = st.selectbox("View detail for:", ["— select —"] + [p.policy_id for p in filtered])
        if selected_id != "— select —":
            p = get_policy(selected_id)
            if p:
                st.markdown(f"**{p.title}** (v{p.version})")
                st.markdown(f"- **Category:** {p.category} | **Owner:** {p.owner}")
                st.markdown(f"- **Effective:** {p.effective_date} | **Next Review:** {p.next_review_date}")
                st.markdown(f"- **Status:** {p.status} | **Compliance Status:** {p.compliance_status()}")
                if p.description:
                    st.markdown(f"- **Description:** {p.description}")
                if p.regulatory_ref:
                    st.markdown(f"- **Regulatory Reference:** {p.regulatory_ref}")
    else:
        st.info("No policies match the current filters.")


# ── ADD ───────────────────────────────────────────────────────────────────────
with tab_add:
    st.subheader("Add New Policy")
    with st.form("add_policy_form"):
        c1, c2 = st.columns(2)
        with c1:
            new_id = st.text_input("Policy ID *", placeholder="POL-013")
            new_title = st.text_input("Title *", placeholder="e.g. BSA Compliance Policy")
            new_category = st.selectbox("Category *", CATEGORIES)
            new_owner = st.text_input("Owner *", placeholder="e.g. Chief Compliance Officer")
            new_version = st.text_input("Version", value="1.0")
        with c2:
            new_effective = st.date_input("Effective Date *", value=date.today())
            new_cycle = st.selectbox("Review Cycle", list(REVIEW_CYCLES.keys()))
            auto_review = date.today() + timedelta(days=REVIEW_CYCLES[new_cycle])
            new_review = st.date_input("Next Review Date *", value=auto_review)
            new_status = st.selectbox("Status", STATUS_OPTIONS)
            new_reg_ref = st.text_input("Regulatory Reference", placeholder="e.g. BSA 31 CFR 1020")

        new_desc = st.text_area("Description", height=80)
        submitted = st.form_submit_button("Add Policy", type="primary")

    if submitted:
        errors = []
        if not new_id.strip():
            errors.append("Policy ID is required.")
        elif policy_id_exists(new_id.strip()):
            errors.append(f"Policy ID '{new_id.strip()}' already exists.")
        if not new_title.strip():
            errors.append("Title is required.")
        if not new_owner.strip():
            errors.append("Owner is required.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            p = Policy(
                policy_id=new_id.strip(),
                title=new_title.strip(),
                category=new_category,
                owner=new_owner.strip(),
                effective_date=new_effective,
                next_review_date=new_review,
                status=new_status,
                description=new_desc.strip(),
                regulatory_ref=new_reg_ref.strip(),
                version=new_version.strip() or "1.0",
                last_updated=date.today(),
            )
            insert_policy(p)
            st.success(f"Policy **{p.policy_id}** added successfully.")
            st.rerun()


# ── EDIT / DELETE ─────────────────────────────────────────────────────────────
with tab_edit:
    st.subheader("Edit or Delete Policy")
    if not policies:
        st.info("No policies to edit.")
    else:
        edit_id = st.selectbox("Select policy to edit:", [p.policy_id for p in policies],
                               format_func=lambda pid: f"{pid} — {next(p.title for p in policies if p.policy_id == pid)}")
        p = get_policy(edit_id)
        if p:
            with st.form("edit_policy_form"):
                ec1, ec2 = st.columns(2)
                with ec1:
                    e_title = st.text_input("Title", value=p.title)
                    e_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(p.category) if p.category in CATEGORIES else 0)
                    e_owner = st.text_input("Owner", value=p.owner)
                    e_version = st.text_input("Version", value=p.version)
                with ec2:
                    e_effective = st.date_input("Effective Date", value=p.effective_date)
                    e_review = st.date_input("Next Review Date", value=p.next_review_date)
                    e_status = st.selectbox("Status", STATUS_OPTIONS, index=STATUS_OPTIONS.index(p.status) if p.status in STATUS_OPTIONS else 0)
                    e_reg_ref = st.text_input("Regulatory Reference", value=p.regulatory_ref)
                e_desc = st.text_area("Description", value=p.description, height=80)

                col_save, col_del = st.columns(2)
                with col_save:
                    save = st.form_submit_button("Save Changes", type="primary")
                with col_del:
                    delete = st.form_submit_button("Delete Policy", type="secondary")

            if save:
                updated = Policy(
                    policy_id=p.policy_id,
                    title=e_title.strip(),
                    category=e_category,
                    owner=e_owner.strip(),
                    effective_date=e_effective,
                    next_review_date=e_review,
                    status=e_status,
                    description=e_desc.strip(),
                    regulatory_ref=e_reg_ref.strip(),
                    version=e_version.strip(),
                    last_updated=date.today(),
                )
                update_policy(updated)
                st.success(f"Policy **{p.policy_id}** updated.")
                st.rerun()

            if delete:
                delete_policy(p.policy_id)
                st.success(f"Policy **{p.policy_id}** deleted.")
                st.rerun()
