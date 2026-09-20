import streamlit as st

from src.ui.components import render_home_page, render_placeholder_page
from src.ui.navigation import DATA_TRUST_PAGES
from src.ui.styles import load_custom_styles

st.set_page_config(
    page_title="DataTrust AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_custom_styles()

with st.sidebar:
    st.markdown(
        """
        <div style='display:flex; align-items:center; gap:12px; margin-bottom: 18px;'>
            <div style='width:42px; height:42px; border-radius:12px; background:linear-gradient(135deg, #3B82F6, #7C3AED); display:flex; align-items:center; justify-content:center; font-weight:700; color:white;'>DT</div>
            <div>
                <div style='font-size:1.05rem; font-weight:700;'>DATA TRUST AI</div>
                <div style='font-size:0.75rem; color:#94A3B8;'>B.Tech Final Year Project</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        list(DATA_TRUST_PAGES.keys()),
        index=0,
        key="data_trust_page",
    )

    st.markdown("---")
    st.caption("DataTrust AI")
    st.caption("B.Tech Final Year Project")

if page == "Home":
    render_home_page()
elif page in DATA_TRUST_PAGES:
    render_placeholder_page(page)
