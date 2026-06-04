import sys
import os
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database import init_db
from src.seed import seed_sample_data

st.set_page_config(
    page_title="Compliance Policy Tracker",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

st.title("📋 Compliance Policy Tracker")
st.markdown(
    "Track, review, and report on compliance policies across AML/BSA, KYC, Data Privacy, "
    "Operational Risk, and more."
)

if "seeded" not in st.session_state:
    added = seed_sample_data()
    st.session_state["seeded"] = True
    if added:
        st.toast(f"Loaded {added} sample policies.", icon="✅")

st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.info("**1 Dashboard**\nOverview & alerts")
with col2:
    st.info("**2 Policies**\nBrowse & manage all policies")
with col3:
    st.info("**3 Review**\nRecord review outcomes")
with col4:
    st.info("**4 Export**\nDownload Excel register")

st.markdown("---")
st.caption("Use the sidebar to navigate.")
