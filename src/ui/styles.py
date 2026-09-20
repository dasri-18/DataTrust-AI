import streamlit as st


def load_custom_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #070B14;
            --bg-secondary: #0B1020;
            --panel: #0F172A;
            --panel-alt: #111827;
            --primary: #3B82F6;
            --purple: #7C3AED;
            --cyan: #06B6D4;
            --teal: #14B8A6;
            --text: #F8FAFC;
            --muted: #94A3B8;
            --border: rgba(148, 163, 184, 0.18);
            --card-shadow: 0 12px 28px rgba(15, 23, 42, 0.25);
        }

        html, body, [data-testid="stAppViewContainer"] {
            background: linear-gradient(180deg, #070B14 0%, #0B1020 100%);
            color: var(--text);
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }

        [data-testid="stSidebar"] {
            background: rgba(10, 14, 24, 0.95);
            border-right: 1px solid var(--border);
        }

        .stApp {
            background: linear-gradient(180deg, #070B14 0%, #0B1020 100%);
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        .metric-card {
            background: rgba(15, 23, 42, 0.9);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 1.1rem 1.15rem;
            box-shadow: var(--card-shadow);
        }

        .metric-label {
            color: var(--muted);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }

        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            line-height: 1.1;
            color: var(--text);
            margin-top: 0.4rem;
        }

        .section-title {
            font-size: 1.4rem;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 0.4rem;
        }

        .subtle-text {
            color: var(--muted);
        }

        .hero-box {
            background: linear-gradient(135deg, rgba(59,130,246,0.14), rgba(124,58,237,0.12));
            border: 1px solid rgba(59,130,246,0.2);
            border-radius: 22px;
            padding: 2rem;
            box-shadow: var(--card-shadow);
        }

        .feature-card {
            background: rgba(15, 23, 42, 0.84);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 1.2rem;
            min-height: 180px;
        }

        .workflow-pill {
            display: inline-block;
            background: rgba(6, 182, 212, 0.09);
            border: 1px solid rgba(6, 182, 212, 0.25);
            border-radius: 999px;
            padding: 0.35rem 0.7rem;
            margin: 0.2rem 0.25rem 0.2rem 0;
            color: #DFFBFF;
            font-size: 0.74rem;
        }

        .status-box {
            border-radius: 14px;
            padding: 0.8rem 1rem;
            border: 1px solid var(--border);
            background: rgba(15, 23, 42, 0.8);
        }

        .stButton > button {
            border-radius: 12px;
            font-weight: 600;
        }

        .stRadio > div {
            gap: 0.3rem;
        }

        .stTabs [role="tablist"] {
            gap: 0.5rem;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
