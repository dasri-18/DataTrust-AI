import streamlit as st


def render_home_page() -> None:
    st.title("DataTrust AI")
    st.caption("Intelligent Dataset Auditing, Repair & Trustworthiness Framework for Machine Learning")

    st.markdown(
        """
        <div class="hero-box">
            <div style="font-size: 0.85rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 0.8rem;">Academic ML Quality Workflow</div>
            <div style="font-size: 2.1rem; font-weight: 800; line-height: 1.12; margin-bottom: 0.8rem; color: #F8FAFC;">
                Analyze dataset quality, identify ML risks, receive explainable repair recommendations, approve changes and validate their impact on downstream machine-learning performance.
            </div>
            <div style="display:flex; gap:0.75rem; flex-wrap:wrap; margin-top: 1.25rem;">
                <a href="#" target="_self"><button style="background: linear-gradient(135deg, #3B82F6, #2563EB); color: white; border: none; padding: 0.75rem 1.2rem; border-radius: 12px; font-weight: 700; cursor: pointer;">Start Dataset Audit</button></a>
                <a href="#" target="_self"><button style="background: rgba(15, 23, 42, 0.8); color: #E2E8F0; border: 1px solid rgba(148,163,184,0.25); padding: 0.75rem 1.2rem; border-radius: 12px; font-weight: 700; cursor: pointer;">Explore Framework</button></a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    cols = st.columns(4)
    feature_cards = [
        ("Dataset Auditing", "Detect missing values, duplicates, inconsistent values and potential data-quality problems."),
        ("ML Risk Analysis", "Identify anomalies, class imbalance and potential leakage indicators."),
        ("Intelligent Repair", "Receive explainable recommendations and approve transformations."),
        ("Trustworthiness Assessment", "Compare measurable dataset-quality dimensions before and after repair."),
    ]

    for col, (title, text) in zip(cols, feature_cards):
        with col:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div style="font-size: 1.05rem; font-weight: 700; margin-bottom: 0.6rem; color: #F8FAFC;">{title}</div>
                    <div style="color: #94A3B8; line-height: 1.6;">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.subheader("Workflow")
    workflow = [
        "Upload",
        "Audit",
        "Analyze",
        "Recommend",
        "Approve",
        "Repair",
        "Re-Audit",
        "Validate",
    ]
    html = "".join(f"<span class='workflow-pill'>{step}</span>" for step in workflow)
    st.markdown(f"<div>{html}</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    status_cols = st.columns(4)
    with status_cols[0]:
        st.markdown(
            """
            <div class="status-box">
                <div class="metric-label">Dataset Status</div>
                <div style="font-size: 1.1rem; color: #F8FAFC; margin-top: 0.45rem;">No dataset uploaded</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with status_cols[1]:
        st.markdown(
            """
            <div class="status-box">
                <div class="metric-label">Audit Status</div>
                <div style="font-size: 1.1rem; color: #F8FAFC; margin-top: 0.45rem;">Not started</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with status_cols[2]:
        st.markdown(
            """
            <div class="status-box">
                <div class="metric-label">Detected Issues</div>
                <div style="font-size: 1.1rem; color: #F8FAFC; margin-top: 0.45rem;">-</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with status_cols[3]:
        st.markdown(
            """
            <div class="status-box">
                <div class="metric-label">Trustworthiness</div>
                <div style="font-size: 1.1rem; color: #F8FAFC; margin-top: 0.45rem;">-</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_placeholder_page(page_name: str) -> None:
    st.title(page_name)
    st.info(f"{page_name} module will be implemented in a later development task.")
    st.markdown(
        """
        This page is currently a placeholder to confirm the navigation structure is working correctly.
        """
    )
