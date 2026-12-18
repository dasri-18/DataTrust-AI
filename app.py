import streamlit as st

from src.ui.components import render_data_trust_page, render_home_page
from src.ui.navigation import DATA_TRUST_PAGES
from src.ui.styles import load_custom_styles

SIDEBAR_ITEMS = list(DATA_TRUST_PAGES.keys())

st.set_page_config(
    page_title="DataTrust AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_custom_styles()

page = st.session_state.get("data_trust_page", "Home")

with st.sidebar:
    st.markdown('<div class="sidebar-label">Navigation</div>', unsafe_allow_html=True)
    selected_item = st.radio(
        " ",
        SIDEBAR_ITEMS,
        index=SIDEBAR_ITEMS.index(page) if page in SIDEBAR_ITEMS else 0,
        key="sidebar_navigation",
        horizontal=False,
    )
    if selected_item:
        page = selected_item
        st.session_state["data_trust_page"] = page

    st.markdown(
        """
        <div class="sidebar-footer">
            <div>DataTrust AI</div>
            <div>B.Tech Final Year Project</div>
            <span>v0.1 Prototype</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

if page == "Home":
    render_home_page()
elif page in DATA_TRUST_PAGES:
    render_data_trust_page(page)
