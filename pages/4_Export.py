import sys
import os
from datetime import datetime

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import get_all_policies
from src.exporter import export_excel
from src.analytics import summary_stats, by_category, by_status

st.set_page_config(page_title="Export — Policy Tracker", page_icon="📥", layout="wide")
st.title("📥 Export Policy Register")

policies = get_all_policies()
stats = summary_stats(policies)

col_left, col_right = st.columns([3, 7])

with col_left:
    st.subheader("Download Report")
    excel_bytes = export_excel(policies)
    if excel_bytes:
        filename = f"compliance_policies_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
        st.download_button(
            label="📥 Download Excel Register",
            data=excel_bytes,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    else:
        st.warning("openpyxl not installed. Run `pip install openpyxl`.")

with col_right:
    st.subheader("Report Preview")
    st.markdown(f"**Total Policies:** {stats['total']} | **Active:** {stats['active']} | **Overdue:** {stats['overdue']} | **Expiring Soon:** {stats['expiring_soon']}")
    st.markdown("---")

    cat_data = by_category(policies)
    status_data = by_status(policies)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**By Category**")
        for cat, cnt in sorted(cat_data.items(), key=lambda x: -x[1]):
            st.markdown(f"- {cat}: **{cnt}**")
    with c2:
        st.markdown("**By Compliance Status**")
        for st_name, cnt in sorted(status_data.items(), key=lambda x: -x[1]):
            icon = {"Overdue": "🔴", "Expiring Soon": "🟡", "Current": "🟢"}.get(st_name, "⚪")
            st.markdown(f"- {icon} {st_name}: **{cnt}**")
