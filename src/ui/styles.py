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
            background: radial-gradient(circle at top left, rgba(59,130,246,0.18), transparent 28%),
                        radial-gradient(circle at top right, rgba(124,58,237,0.16), transparent 30%),
                        linear-gradient(180deg, #070B14 0%, #0B1020 100%);
            color: var(--text);
            font-family: 'Inter', 'Segoe UI', sans-serif;
            animation: fadeIn 0.8s ease-out;
        }

        header[data-testid="stHeader"] { background: transparent; }
        [data-testid="stDecoration"] { display: none; }
        .stAppHeader { background: transparent; }

        div[data-testid="stToolbar"] {
            display: flex !important;
            position: relative !important;
            width: 100% !important;
            height: 100% !important;
        }

        [data-testid="stExpandSidebarButton"] {
            display: flex !important;
            position: fixed !important;
            top: 0.65rem !important;
            left: 0.65rem !important;
            z-index: 1000 !important;
            width: 2.35rem !important;
            height: 2.35rem !important;
            align-items: center !important;
            justify-content: center !important;
            border: 1px solid rgba(148,163,184,0.32) !important;
            border-radius: 8px !important;
            background: rgba(15,23,42,0.9) !important;
            color: #F8FAFC !important;
        }

        [data-testid="stExpandSidebarButton"] button {
            width: 100% !important;
            height: 100% !important;
            color: #F8FAFC !important;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes floatCard {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-4px); }
        }

        [data-testid="stSidebar"] {
            background: rgba(10, 14, 24, 0.95);
            border-right: 1px solid var(--border);
            padding-top: 0.2rem;
            width: 280px;
        }

        [data-testid="stSidebar"] > div {
            padding-top: 0;
        }

        [data-testid="stSidebar"] .stRadio {
            padding-top: 0.1rem;
        }

        [data-testid="stSidebar"] .stRadio > div {
            gap: 0.16rem;
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] label {
            font-size: 0.93rem;
            letter-spacing: 0.01em;
        }

        [data-testid="stSidebar"] .stImage {
            margin-top: 0;
            margin-bottom: 0.2rem;
            background: transparent;
            border: none;
            padding: 0;
            box-shadow: none;
            width: 100%;
            display: flex;
            justify-content: flex-start;
        }

        [data-testid="stSidebar"] .stImage img {
            display: block;
            max-width: 150px;
            width: 100%;
            height: auto;
            background: transparent;
            border: none;
            border-radius: 0;
            box-shadow: none;
            padding: 0;
            object-fit: contain;
        }

        [data-testid="stSidebar"] label {
            color: var(--text);
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] > div {
            background: transparent;
            padding: 0.5rem 0.6rem;
            border-radius: 10px;
            margin: 0.06rem 0;
            min-height: 2.25rem;
            line-height: 1.3;
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] > div:hover {
            background: rgba(59,130,246,0.04);
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] input:checked + div {
            color: var(--text) !important;
            background: transparent !important;
            border: none !important;
            border-radius: 0 !important;
            font-weight: 600;
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] input:checked + div > span:first-child {
            background: #3B82F6 !important;
            border-color: #3B82F6 !important;
            box-shadow: 0 0 0 2px rgba(59,130,246,0.18);
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] input + div > span:first-child {
            border: 1.5px solid rgba(148,163,184,0.8) !important;
            background: transparent !important;
            width: 0.72rem !important;
            height: 0.72rem !important;
            border-radius: 50% !important;
            margin-right: 0.6rem !important;
        }

        [data-testid="stSidebar"] [data-baseweb="radio"] input + div > span:last-child {
            color: #F8FAFC;
            font-weight: 500;
            text-decoration: none !important;
        }

        .sidebar-footer {
            margin-top: 1.1rem;
            padding-top: 0.75rem;
            border-top: 1px solid rgba(148,163,184,0.12);
            color: #94A3B8;
            font-size: 0.68rem;
            line-height: 1.5;
        }

        .sidebar-footer span {
            color: #64748B;
        }

        .stApp {
            background: transparent;
        }

        .block-container {
            padding-top: 0.5rem;
            padding-bottom: 2rem;
            max-width: 1350px;
        }

        .sidebar-section {
            margin-top: 1.05rem;
            margin-bottom: 0.28rem;
            padding-left: 0.2rem;
            color: #7B8798;
            font-size: 0.6rem;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            font-weight: 700;
            line-height: 1.15;
        }

        .sidebar-section:first-child {
            margin-top: 0.35rem;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.42rem;
            padding: 0.3rem 0.76rem;
            border: 1px solid rgba(148,163,184,0.18);
            border-radius: 999px;
            background: rgba(15,23,42,0.45);
            color: #E2E8F0;
            font-size: 0.57rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 0.9rem;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.02);
        }

        .hero-badge-dot {
            width: 0.45rem;
            height: 0.45rem;
            border-radius: 50%;
            background: linear-gradient(135deg, #60A5FA, #8B5CF6);
            box-shadow: 0 0 10px rgba(96,165,250,0.7);
        }

        .eyebrow {
            color: #8AB4FF;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.9rem;
        }

        .hero-title {
            font-size: clamp(2.35rem, 3.8vw, 3.9rem);
            line-height: 0.96;
            font-weight: 800;
            letter-spacing: -0.06em;
            margin: 0 0 1rem 0;
            color: var(--text);
        }

        .hero-title span {
            background: linear-gradient(90deg, #60A5FA 0%, #8B5CF6 45%, #22D3EE 100%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .hero-text {
            max-width: 650px;
            color: #CBD5E1;
            font-size: 1.05rem;
            line-height: 1.7;
            margin: 0 0 1.4rem 0;
        }

        .hero-actions {
            display: flex;
            gap: 0.75rem;
            flex-wrap: wrap;
            margin-top: 0.75rem;
        }

        .primary-btn, .secondary-btn {
            border-radius: 12px;
            border: 1px solid transparent;
            font-weight: 700;
            padding: 0.75rem 1.25rem;
            font-size: 0.96rem;
            cursor: pointer;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }

        .primary-btn {
            background: linear-gradient(135deg, #3B82F6, #7C3AED);
            color: white;
            box-shadow: 0 12px 24px rgba(59,130,246,0.22);
        }

        .secondary-btn {
            background: rgba(15, 23, 42, 0.8);
            border-color: rgba(148,163,184,0.18);
            color: var(--text);
        }

        .primary-btn:hover, .secondary-btn:hover {
            transform: translateY(-1px);
        }

        .section-head {
            margin: 2rem 0 1rem 0;
            color: #E2E8F0;
            font-size: 0.74rem;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            font-weight: 700;
        }

        .data-card {
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.86), rgba(15, 23, 42, 0.72));
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 18px;
            box-shadow: 0 14px 28px rgba(15, 23, 42, 0.22), inset 0 1px 0 rgba(148, 163, 184, 0.05);
            transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
            position: relative;
            overflow: hidden;
        }

        .data-card:hover {
            transform: translateY(-4px);
            border-color: rgba(96, 165, 250, 0.35);
            box-shadow: 0 18px 30px rgba(59, 130, 246, 0.12), 0 12px 22px rgba(15, 23, 42, 0.22);
        }

        .feature-card {
            padding: 1.1rem 1rem;
            min-height: 170px;
            border-radius: 16px;
        }

        .feature-card::before {
            content: "";
            position: absolute;
            inset: 0 auto auto 0;
            width: 100%;
            height: 2px;
            background: linear-gradient(90deg, #3B82F6, #7C3AED, #22D3EE);
        }

        .feature-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 2.1rem;
            height: 2.1rem;
            border-radius: 10px;
            margin-bottom: 0.75rem;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
        }

        .feature-icon svg {
            width: 1.05rem;
            height: 1.05rem;
            stroke: currentColor;
            stroke-width: 1.8;
            stroke-linecap: round;
            stroke-linejoin: round;
            fill: none;
        }

        .feature-icon--blue {
            color: #9CC3FF;
            background: rgba(59,130,246,0.12);
        }

        .feature-icon--purple {
            color: #C6B4FF;
            background: rgba(124,58,237,0.12);
        }

        .feature-icon--cyan {
            color: #9BE7FF;
            background: rgba(6,182,212,0.12);
        }

        .feature-icon--indigo {
            color: #B7C5FF;
            background: rgba(99,102,241,0.12);
        }

        .feature-title {
            font-size: 1.08rem;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 0.55rem;
        }

        .feature-text {
            color: var(--muted);
            font-size: 0.94rem;
            line-height: 1.6;
        }

        .workflow-wrap {
            display: flex;
            flex-wrap: nowrap;
            gap: 0.75rem;
            margin-top: 0.75rem;
            align-items: stretch;
            min-height: 86px;
        }

        .workflow-step {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: 1 1 0;
            min-height: 86px;
            background: linear-gradient(180deg, rgba(15,23,42,0.84), rgba(15,23,42,0.7));
            border: 1px solid rgba(148,163,184,0.12);
            border-radius: 16px;
            padding: 0.9rem 0.7rem;
            color: #E2E8F0;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-align: center;
            position: relative;
            overflow: hidden;
        }

        .workflow-step::before {
            content: "";
            position: absolute;
            inset: auto 0 0 0;
            height: 2px;
            background: linear-gradient(90deg, #3B82F6, #7C3AED, #22D3EE);
            opacity: 0.8;
        }

        .status-box {
            border-radius: 16px;
            padding: 0.9rem 1rem;
        }

        .metric-label {
            color: var(--muted);
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
        }

        .status-value {
            color: var(--text);
            font-size: 1.08rem;
            margin-top: 0.5rem;
        }

        .stButton > button {
            border-radius: 12px;
            font-weight: 600;
            transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
        }

        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 20px rgba(59,130,246,0.18);
            filter: brightness(1.05);
        }

        .stRadio > div {
            gap: 0.3rem;
        }

        .stTabs [role="tablist"] {
            gap: 0.5rem;
        }

        @media (max-width: 900px) {
            .workflow-wrap {
                flex-wrap: wrap;
            }

            .workflow-step {
                flex-basis: calc(50% - 0.75rem);
            }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation: none !important;
                transition: none !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
