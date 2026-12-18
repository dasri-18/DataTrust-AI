from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO

from src.analysis import (
    analyze_risks,
    audit_quality,
    build_recommendations,
    compare_datasets,
    compute_quality_score,
    detect_na_values,
    evaluate_model,
    generate_report_data,
    get_column_stats,
    load_dataset,
    profile_dataset,
    repair_dataset,
    to_csv_bytes,
    to_excel_bytes,
)
from src.ui.navigation import DATA_TRUST_PAGES

LOGO_PATH = Path(__file__).resolve().parents[2] / "assets" / "logo_clean.png"
FALLBACK_LOGO_PATH = Path(__file__).resolve().parents[2] / "assets" / "image.png"


def render_home_page() -> None:
    st.markdown(
        """
        <div class="hero-badge"><span class="hero-badge-dot"></span>B.TECH FINAL YEAR PROJECT</div>
        <div class="eyebrow">AI-POWERED DATA QUALITY FRAMEWORK</div>
        <h1 class="hero-title">Build better ML<br>with <span>better data</span>.</h1>
        <p class="hero-text">Audit dataset quality, identify ML risks, apply human-approved repairs and measure their real impact on machine-learning models.</p>
        <div class="hero-actions">
            <button class="primary-btn">Start New Audit</button>
            <button class="secondary-btn">View Workflow</button>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown('<div class="section-head"><span>Core capabilities</span></div>', unsafe_allow_html=True)
    cols = st.columns(4)
    feature_cards = [
        (
            "Dataset Audit",
            "Detect missing values, duplicates, inconsistency and quality risks.",
            "blue",
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3.5h7l5 5V19a1.5 1.5 0 0 1-1.5 1.5h-10A1.5 1.5 0 0 1 6 19V5a1.5 1.5 0 0 1 1.5-1.5Z"/><path d="M14 3.5V9h5"/><path d="M9 13h6"/><path d="M9 17h6"/></svg>',
        ),
        (
            "ML Risk Analysis",
            "Surface anomalies, class imbalance and leakage indicators.",
            "purple",
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v7"/><path d="M12 16.5v4"/><path d="M5.5 8.5h13"/><path d="M7.5 16.5h9"/><path d="M9 8.5 12 5l3 3.5"/></svg>',
        ),
        (
            "Human-Guided Repair",
            "Review explainable recommendations before any data changes.",
            "cyan",
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.5 4.5a2.8 2.8 0 0 0-3.8 0L5 6.2a2.8 2.8 0 0 0 0 3.8l7.2 7.2a2.8 2.8 0 0 0 3.8 0l1.7-1.7a2.8 2.8 0 0 0 0-3.8L10.5 4.5Z"/><path d="m14.5 9.5 2.8 2.8"/><path d="M9 18.5l-4 1 1-4"/></svg>',
        ),
        (
            "ML Impact Validation",
            "Compare original and repaired data with real downstream checks.",
            "indigo",
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 18.5V8.5"/><path d="M10 18.5v-12"/><path d="M15 18.5v-8"/><path d="M20 18.5v-15"/><path d="M3.5 18.5h17"/></svg>',
        ),
    ]

    for col, (title, text, color, icon_svg) in zip(cols, feature_cards):
        with col:
            st.markdown(
                f"""
                <div class="feature-card data-card">
                    <div class="feature-icon feature-icon--{color}">{icon_svg}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-text">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

    st.markdown('<div class="section-head"><span>From raw data to ML-ready insight</span></div>', unsafe_allow_html=True)
    workflow = [
        "01 Upload",
        "02 Profile",
        "03 Audit",
        "04 Analyze",
        "05 Recommend",
        "06 Approve",
        "07 Repair",
        "08 Validate",
    ]
    workflow_html = "".join(f"<div class='workflow-step'><span>{label}</span></div>" for label in workflow)
    st.markdown(f"<div class='workflow-wrap'>{workflow_html}</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

    st.markdown('<div class="section-head"><span>Current analysis</span></div>', unsafe_allow_html=True)
    status_cols = st.columns(4)
    status_items = [
        ("Dataset", "No dataset loaded"),
        ("Audit", "Not started"),
        ("Issues", "—"),
        ("Trust Indicator", "—"),
    ]
    for col, (label, value) in zip(status_cols, status_items):
        with col:
            st.markdown(
                f"""
                <div class="data-card status-box">
                    <div class="metric-label">{label}</div>
                    <div class="status-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_upload_dataset_page() -> None:
    raw_dir = Path(__file__).resolve().parents[2] / "data" / "raw"
    processed_dir = Path(__file__).resolve().parents[2] / "data" / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    raw_files = sorted(raw_dir.glob("*.csv")) + sorted(raw_dir.glob("*.xlsx")) + sorted(raw_dir.glob("*.xls"))

    st.markdown(
        """
        <style>
        .upload-page { max-width: 960px; }
        .section-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 0 0 0.5rem 0;
            letter-spacing: -0.02em;
        }
        .section-subtitle {
            color: #94A3B8;
            font-size: 0.95rem;
            margin-bottom: 1.5rem;
        }
        /* Upload Dropzone */
        .upload-dropzone {
            border: 2px dashed rgba(59,130,246,0.35);
            border-radius: 16px;
            padding: 3rem 2rem;
            text-align: center;
            background: linear-gradient(180deg, rgba(15,23,42,0.7), rgba(15,23,42,0.5));
            transition: border-color 0.2s ease, background 0.2s ease, box-shadow 0.2s ease;
            position: relative;
            cursor: pointer;
            margin-bottom: 1.5rem;
        }
        .upload-dropzone:hover {
            border-color: #3B82F6;
            background: linear-gradient(180deg, rgba(15,23,42,0.9), rgba(15,23,42,0.75));
            box-shadow: 0 0 24px rgba(59,130,246,0.15);
        }
        .upload-dropzone.active {
            border-color: #3B82F6;
            background: linear-gradient(180deg, rgba(59,130,246,0.12), rgba(124,58,237,0.08));
        }
        .drop-icon {
            width: 3rem;
            height: 3rem;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 1rem;
            background: rgba(59,130,246,0.12);
            border-radius: 50%;
            color: #60A5FA;
        }
        .drop-icon svg { width: 1.8rem; height: 1.8rem; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
        .drop-title { font-size: 1.2rem; font-weight: 700; color: #F8FAFC; margin-bottom: 0.4rem; }
        .drop-subtitle { color: #94A3B8; font-size: 0.95rem; margin-bottom: 1rem; }
        .drop-formats { font-size: 0.75rem; color: #64748B; letter-spacing: 0.05em; text-transform: uppercase; }
        /* Choose File Button */
        .choose-file-btn {
            display: inline-flex;
            align-items: center;
            gap: 0.6rem;
            margin-top: 1.25rem;
            padding: 0.95rem 2rem;
            background: linear-gradient(135deg, #3B82F6, #7C3AED);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: 700;
            cursor: pointer;
            transition: transform 0.15s ease, opacity 0.15s ease, box-shadow 0.15s ease;
            box-shadow: 0 6px 18px rgba(59,130,246,0.3);
        }
        .choose-file-btn:hover { transform: translateY(-2px); opacity: 0.95; box-shadow: 0 10px 24px rgba(59,130,246,0.4); }
        .choose-file-btn:focus-visible { outline: 2px solid #60A5FA; outline-offset: 2px; }
        .choose-file-btn svg { width: 1.15rem; height: 1.15rem; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
        .stFileUploader > section > button, .stFileUploader > section > div, .stFileUploader input[type="file"] { display: none !important; }
        /* File Manager */
        .file-manager {
            border: 1px solid rgba(148,163,184,0.18);
            border-radius: 16px;
            background: linear-gradient(180deg, rgba(15,23,42,0.8), rgba(15,23,42,0.6));
            padding: 1.5rem;
            margin-top: 1rem;
        }
        .fm-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1.25rem;
            padding-bottom: 0.85rem;
            border-bottom: 1px solid rgba(148,163,184,0.12);
        }
        .fm-header-left { display: flex; align-items: center; gap: 0.6rem; }
        .fm-icon {
            width: 2rem; height: 2rem; border-radius: 8px;
            background: linear-gradient(135deg, rgba(59,130,246,0.2), rgba(124,58,237,0.15));
            color: #60A5FA; display: flex; align-items: center; justify-content: center;
        }
        .fm-icon svg { width: 1.1rem; height: 1.1rem; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
        .fm-title { font-size: 1rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: #E2E8F0; }
        .fm-count { font-size: 0.75rem; color: #94A3B8; background: rgba(15,23,42,0.6); padding: 0.2rem 0.6rem; border-radius: 999px; border: 1px solid rgba(148,163,184,0.15); }
        .file-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
        .file-table thead th {
            text-align: left; color: #94A3B8; font-weight: 600;
            padding: 0.75rem 0.85rem; border-bottom: 1px solid rgba(148,163,184,0.12);
            font-size: 0.68rem; letter-spacing: 0.08em; text-transform: uppercase;
        }
        .file-table tbody td { padding: 0.85rem; border-bottom: 1px solid rgba(148,163,184,0.06); color: #CBD5E1; vertical-align: middle; }
        .file-table tbody tr:hover td { background: rgba(59,130,246,0.04); }
        .file-table tbody tr:last-child td { border-bottom: none; }
        .file-name-cell { font-weight: 600; color: #F8FAFC; display: flex; align-items: center; gap: 0.6rem; }
        .file-icon { width: 1.25rem; height: 1.25rem; border-radius: 6px; background: rgba(59,130,246,0.12); color: #60A5FA; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
        .file-icon svg { width: 0.85rem; height: 0.85rem; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
        .file-ext { font-size: 0.65rem; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.04em; }
        .quality-badges { display: flex; flex-wrap: wrap; gap: 0.35rem; }
        .q-badge {
            display: inline-flex; align-items: center; gap: 0.25rem;
            padding: 0.2rem 0.55rem; border-radius: 999px;
            font-size: 0.62rem; font-weight: 700; letter-spacing: 0.02em;
            text-transform: uppercase; white-space: nowrap;
        }
        .q-badge.missing { background: rgba(251,146,60,0.15); border: 1px solid rgba(251,146,60,0.3); color: #FBBF24; }
        .q-badge.missing.high { background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.3); color: #EF4444; }
        .q-badge.duplicates { background: rgba(139,92,246,0.15); border: 1px solid rgba(139,92,246,0.3); color: #A78BFA; }
        .q-badge.duplicates.high { background: rgba(168,85,247,0.15); border: 1px solid rgba(168,85,247,0.3); color: #A855F7; }
        .q-badge.clean { background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3); color: #10B981; }
        .q-badge svg { width: 0.65rem; height: 0.65rem; fill: none; stroke: currentColor; stroke-width: 2.5; stroke-linecap: round; }
        .btn-load {
            background: linear-gradient(135deg, #3B82F6, #7C3AED);
            color: white; border: none; border-radius: 8px;
            padding: 0.5rem 1rem; font-size: 0.8rem; font-weight: 700;
            cursor: pointer; transition: transform 0.15s ease, opacity 0.15s ease, box-shadow 0.15s ease;
            white-space: nowrap; box-shadow: 0 4px 12px rgba(59,130,246,0.25);
        }
        .btn-load:hover { opacity: 0.9; transform: translateY(-1px); box-shadow: 0 6px 16px rgba(59,130,246,0.35); }
        .btn-load:disabled { opacity: 0.5; cursor: not-allowed; transform: none; box-shadow: none; }
        .empty-state { text-align: center; padding: 3rem 2rem; color: #94A3B8; }
        .empty-state svg { width: 3rem; height: 3rem; margin: 0 auto 1rem; color: #475569; }
        .success-panel {
            margin-top: 1.25rem; padding: 1.15rem 1.25rem;
            border-radius: 12px;
            background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(16,185,129,0.05));
            border: 1px solid rgba(16,185,129,0.25);
        }
        .success-header { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem; }
        .success-check { width: 1.25rem; height: 1.25rem; border-radius: 50%; background: #10B981; color: white; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
        .success-check svg { width: 0.7rem; height: 0.7rem; stroke: white; stroke-width: 2.5; fill: none; }
        .success-title { font-size: 0.95rem; font-weight: 700; color: #F8FAFC; }
        .success-source { font-size: 0.78rem; color: #4ADE80; font-weight: 600; }
        .meta-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.75rem; margin-top: 0.85rem; }
        .meta-card {
            background: rgba(15,23,42,0.55); border: 1px solid rgba(148,163,184,0.12);
            border-radius: 12px; padding: 0.85rem; text-align: center;
            transition: border-color 0.2s ease, background 0.2s ease;
        }
        .meta-card:hover { border-color: rgba(59,130,246,0.3); background: rgba(15,23,42,0.75); }
        .meta-card .meta-value { font-size: 1.35rem; font-weight: 800; color: #F8FAFC; line-height: 1.2; }
        .meta-card .meta-label { font-size: 0.65rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 0.3rem; font-weight: 600; }
        .meta-card .meta-sublabel { font-size: 0.6rem; color: #64748B; margin-top: 0.15rem; }
        .preview-section { margin-top: 1.25rem; }
        .preview-title { font-size: 0.85rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #94A3B8; margin-bottom: 0.6rem; }
        /* Dataset Comparison */
        .comparison-panel {
            margin-top: 1.5rem; padding: 1.25rem;
            border-radius: 14px;
            background: linear-gradient(135deg, rgba(59,130,246,0.08), rgba(124,58,237,0.05));
            border: 1px solid rgba(59,130,246,0.2);
        }
        .comparison-title { font-size: 0.9rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #60A5FA; margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem; }
        .comparison-title svg { width: 1.1rem; height: 1.1rem; stroke: currentColor; fill: none; stroke-width: 2; }
        .comparison-table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
        .comparison-table th { text-align: left; color: #94A3B8; font-weight: 600; padding: 0.6rem 0.75rem; border-bottom: 1px solid rgba(148,163,184,0.12); font-size: 0.65rem; letter-spacing: 0.06em; text-transform: uppercase; }
        .comparison-table td { padding: 0.6rem 0.75rem; border-bottom: 1px solid rgba(148,163,184,0.06); color: #CBD5E1; }
        .comparison-table tr:last-child td { border-bottom: none; }
        .comparison-table .metric-name { font-weight: 600; color: #F8FAFC; }
        .comparison-table .metric-prev { color: #FBBF24; }
        .comparison-table .metric-new { color: #10B981; font-weight: 600; }
        .comparison-table .metric-delta { font-weight: 700; }
        .comparison-table .delta-up { color: #EF4444; }
        .comparison-table .delta-down { color: #10B981; }
        .comparison-table .delta-same { color: #94A3B8; }
        /* Save Panel */
        .save-panel {
            margin-top: 1.25rem; padding: 1.25rem;
            border-radius: 12px;
            background: rgba(15,23,42,0.6);
            border: 1px solid rgba(148,163,184,0.18);
        }
        .save-title { font-size: 0.85rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #94A3B8; margin-bottom: 0.75rem; }
        .btn-save {
            background: linear-gradient(135deg, #10B981, #059669);
            color: white; border: none; border-radius: 10px;
            padding: 0.75rem 1.5rem; font-size: 0.9rem; font-weight: 700;
            cursor: pointer; transition: transform 0.15s ease, opacity 0.15s ease, box-shadow 0.15s ease;
            box-shadow: 0 6px 18px rgba(16,185,129,0.3);
        }
        .btn-save:hover { transform: translateY(-2px); opacity: 0.95; box-shadow: 0 10px 24px rgba(16,185,129,0.4); }
        .btn-save:disabled { opacity: 0.5; cursor: not-allowed; transform: none; box-shadow: none; }
        .save-msg { margin-top: 0.75rem; padding: 0.75rem; border-radius: 8px; font-size: 0.8rem; }
        .save-success { background: rgba(16,185,129,0.15); border: 1px solid rgba(16,185,129,0.3); color: #4ADE80; }
        .save-error { background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.3); color: #FCA5A5; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --- Upload Section ---
    st.markdown('<div class="upload-page">', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Upload Dataset</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Drag & drop or click the button below to select a CSV or Excel file. The dataset becomes the active feature for the entire workflow.</div>', unsafe_allow_html=True)

    # Hidden file uploader
    uploaded = st.file_uploader(
        " ",
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
        accept_multiple_files=True,
        key="dataset_uploader",
    )

    # Custom dropzone UI
    dropzone_class = "upload-dropzone active" if uploaded else "upload-dropzone"
    st.markdown(
        f"""
        <div class="{dropzone_class}" id="dropzone">
            <div class="drop-icon">
                <svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            </div>
            <div class="drop-title">Drop dataset here or click below</div>
            <div class="drop-subtitle">Supports CSV, XLSX, XLS — max 200MB</div>
            <div class="drop-formats">.csv  ·  .xlsx  ·  .xls</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Visible Choose File button
    col_btn, _ = st.columns([1, 5])
    with col_btn:
        if st.button("Choose Dataset", key="choose_file_btn", use_container_width=True):
            st.session_state["_trigger_upload"] = True

    # JavaScript to click the hidden file input when our button is pressed
    if st.session_state.get("_trigger_upload"):
        st.session_state["_trigger_upload"] = False
        st.markdown(
            """
            <script>
            (function() {
                const uploader = document.querySelector('[data-testid="stFileUploader"] input[type="file"]');
                if (uploader) uploader.click();
            })();
            </script>
            """,
            unsafe_allow_html=True,
        )

    # Handle one or multiple uploaded files.
    if uploaded:
        for index, uploaded_file in enumerate(uploaded):
            try:
                df = load_dataset(uploaded_file)
                if df.empty:
                    st.error(f"{uploaded_file.name} is empty. Upload a file with at least one data row.")
                    continue
            except Exception as exc:  # noqa: BLE001
                st.error(f"Failed to read {uploaded_file.name}: {exc}")
                continue

            if "dataset" in st.session_state and st.session_state["dataset"] is not None:
                st.session_state["previous_dataset"] = st.session_state["dataset"].copy()
                st.session_state["previous_dataset_name"] = st.session_state.get("dataset_name", "previous")
            st.session_state["dataset"] = df.copy()
            st.session_state["raw_dataset"] = df.copy()
            st.session_state["cleaned_dataset"] = df.copy()
            st.session_state["dataset_name"] = uploaded_file.name
            st.session_state["dataset_size"] = getattr(uploaded_file, "size", None)
            st.session_state["dataset_source"] = "upload"
            st.session_state["cleaning_operations"] = []
            st.session_state["dataset_approved"] = False
            st.session_state["pending_cleaned_dataset"] = None
            st.session_state["pending_cleaning_operations"] = []
            st.session_state["_repair_preview_active"] = False
            st.session_state["_repair_preview"] = None
            st.session_state["_repair_operations"] = []
            st.session_state["_show_comparison"] = True

            try:
                raw_path = raw_dir / uploaded_file.name
                raw_path.write_bytes(uploaded_file.getvalue())
            except Exception as exc:  # noqa: BLE001
                st.warning(f"The dataset is active, but could not be cached in data/raw: {exc}")

            st.success(
                f"Uploaded {uploaded_file.name}: {len(df):,} rows x {len(df.columns):,} columns"
            )

    st.markdown("</div>", unsafe_allow_html=True)

    # --- File Manager Section ---
    st.markdown('<div class="file-manager">', unsafe_allow_html=True)

    # Pre-compute file stats
    file_stats = []
    for path in raw_files:
        try:
            if path.suffix.lower() in (".xlsx", ".xls"):
                df = pd.read_excel(path)
            else:
                df = pd.read_csv(path)
            rows, cols = df.shape
            missing = int(df.isna().sum().sum())
            duplicates = int(df.duplicated().sum())
            ftype = path.suffix.lower().lstrip(".").upper()
            missing_pct = (missing / (rows * cols) * 100) if (rows * cols) > 0 else 0
            dup_pct = (duplicates / rows * 100) if rows > 0 else 0
        except Exception:
            rows = cols = missing = duplicates = ftype = missing_pct = dup_pct = "-"
        file_stats.append((path, rows, cols, ftype, missing, missing_pct, duplicates, dup_pct))

    st.markdown(
        f"""
        <div class="fm-header">
            <div class="fm-header-left">
                <div class="fm-icon"><svg viewBox="0 0 24 24"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h15l3.5 3.5L22 19z"/><path d="M2 13h5"/><path d="M16 3h5"/><path d="M16 17h5"/></svg></div>
                <div class="fm-title">Raw Datasets</div>
            </div>
            <span class="fm-count">{len(file_stats)} file(s)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not file_stats:
        st.markdown(
            """
            <div class="empty-state">
                <svg viewBox="0 0 24 24"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h15l3.5 3.5L22 19z"/><path d="M2 13h5"/><path d="M16 3h5"/><path d="M16 17h5"/></svg>
                <div style="font-size: 1rem; font-weight: 600; color: #CBD5E1; margin-bottom: 0.5rem;">No raw datasets found</div>
                <div style="max-width: 380px; margin: 0 auto;">Add CSV or Excel files to <code style="background:rgba(15,23,42,0.6);padding:0.15rem 0.4rem;border-radius:4px;">data/raw/</code> to make them available here.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        # Table header
        st.markdown(
            """
            <table class="file-table"><thead>
            <tr>
                <th style="width:35%">File</th>
                <th style="width:10%">Type</th>
                <th style="width:10%">Rows</th>
                <th style="width:12%">Cols</th>
                <th style="width:18%">Quality</th>
                <th style="width:15%">Action</th>
            </tr>
            </thead><tbody>
            """,
            unsafe_allow_html=True,
        )

        for idx, (path, rows, cols, ftype, missing, missing_pct, duplicates, dup_pct) in enumerate(file_stats):
            # Quality badges
            badges = []
            if missing != "-":
                if missing == 0:
                    badges.append('<span class="q-badge clean"><svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg> Clean</span>')
                else:
                    missing_class = "high" if isinstance(missing_pct, (int, float)) and missing_pct >= 20 else ""
                    badges.append(f'<span class="q-badge missing {missing_class}"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> {missing} missing ({missing_pct:.1f}%)</span>')
            if duplicates != "-" and duplicates > 0:
                dup_class = "high" if isinstance(dup_pct, (int, float)) and dup_pct >= 10 else ""
                badges.append(f'<span class="q-badge duplicates {dup_class}"><svg viewBox="0 0 24 24"><rect x="2" y="4" width="7" height="7" rx="1"/><rect x="15" y="4" width="7" height="7" rx="1"/><rect x="2" y="13" width="7" height="7" rx="1"/><rect x="15" y="13" width="7" height="7" rx="1"/></svg> {duplicates} duplicates ({dup_pct:.1f}%)</span>')

            badges_html = "".join(badges) if badges else '<span class="q-badge clean"><svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg> Clean</span>'

            st.markdown(
                f"""
                <tr>
                    <td class="file-name-cell">
                        <div class="file-icon"><svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg></div>
                        <span class="file-ext">{ftype}</span>
                        {path.name}
                    </td>
                    <td>{ftype}</td>
                    <td>{rows}</td>
                    <td>{cols}</td>
                    <td><div class="quality-badges">{badges_html}</div></td>
                    <td></td>
                </tr>
                """,
                unsafe_allow_html=True,
            )

            # Load button
            col_load, _ = st.columns([1, 4])
            with col_load:
                if st.button(f"Load", key=f"load_{path.name}_{idx}", use_container_width=True):
                    try:
                        if path.suffix.lower() in (".xlsx", ".xls"):
                            df = pd.read_excel(path)
                        else:
                            df = pd.read_csv(path)
                        # Store previous dataset for comparison
                        if "dataset" in st.session_state and st.session_state["dataset"] is not None:
                            st.session_state["previous_dataset"] = st.session_state["dataset"].copy()
                            st.session_state["previous_dataset_name"] = st.session_state.get("dataset_name", "previous")
                        st.session_state["dataset"] = df
                        st.session_state["raw_dataset"] = df.copy()
                        st.session_state["cleaned_dataset"] = df.copy()
                        st.session_state["dataset_name"] = path.name
                        st.session_state["dataset_size"] = path.stat().st_size
                        st.session_state["dataset_bytes"] = None
                        st.session_state["dataset_source"] = path.name
                        st.session_state["cleaning_operations"] = []
                        st.session_state["dataset_approved"] = False
                        st.session_state["pending_cleaned_dataset"] = None
                        st.session_state["pending_cleaning_operations"] = []
                        st.session_state["_repair_preview_active"] = False
                        st.session_state["_repair_preview"] = None
                        st.session_state["_repair_operations"] = []
                        st.session_state["_last_loaded"] = path.name
                        st.session_state["_show_comparison"] = True
                        st.rerun()
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Failed to load {path.name}: {exc}")

        st.markdown("</tbody></table>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # --- Dataset Comparison Panel ---
    if st.session_state.get("_show_comparison") and st.session_state.get("previous_dataset") is not None:
        prev_df = st.session_state["previous_dataset"]
        curr_df = st.session_state["dataset"]
        prev_name = st.session_state.get("previous_dataset_name", "Previous")
        curr_name = st.session_state.get("dataset_name", "Current")

        # Use the compare_datasets function from analysis
        from src.analysis import compare_datasets, profile_dataset
        comparison = compare_datasets(prev_df, curr_df)

        st.markdown(
            f"""
            <div class="comparison-panel">
                <div class="comparison-title">
                    <svg viewBox="0 0 24 24"><path d="M18 16l4-4-4-4"/><path d="M6 16l4-4-4-4"/><path d="M6 8l4 4-4 4"/><path d="M18 8l4 4-4 4"/></svg>
                    Dataset Comparison: {prev_name} → {curr_name}
                </div>
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th>Previous</th>
                            <th>Current</th>
                            <th>Change</th>
                        </tr>
                    </thead>
                    <tbody>
            """,
            unsafe_allow_html=True,
        )

        for _, row in comparison.iterrows():
            metric = row["metric"]
            before = row["before"]
            after = row["after"]
            delta = after - before
            if delta > 0:
                delta_class = "delta-up"
                delta_str = f"+{delta:,}"
            elif delta < 0:
                delta_class = "delta-down"
                delta_str = f"{delta:,}"
            else:
                delta_class = "delta-same"
                delta_str = "No change"

            st.markdown(
                f"""
                <tr>
                    <td class="metric-name">{metric}</td>
                    <td class="metric-prev">{before:,}</td>
                    <td class="metric-new">{after:,}</td>
                    <td class="metric-delta {delta_class}">{delta_str}</td>
                </tr>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
                    </tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- Active Dataset Panel ---
    if st.session_state.get("dataset") is not None:
        df = st.session_state["dataset"]
        name = st.session_state.get("dataset_name", "dataset")
        source = st.session_state.get("dataset_source", "upload")

        missing_total = int(df.isna().sum().sum())
        dup_total = int(df.duplicated().sum())
        missing_pct = (missing_total / (len(df) * len(df.columns)) * 100) if (len(df) * len(df.columns)) > 0 else 0
        dup_pct = (dup_total / len(df) * 100) if len(df) > 0 else 0

        st.markdown(
            f"""
            <div class="success-panel">
                <div class="success-header">
                    <div class="success-check"><svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg></div>
                    <div>
                        <div class="success-title">{name}</div>
                        <div class="success-source">Loaded from {source} · Active feature</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Meta grid with 4 cards
        st.markdown(
            f"""
            <div class="meta-grid">
                <div class="meta-card">
                    <div class="meta-value">{len(df):,}</div>
                    <div class="meta-label">Rows</div>
                </div>
                <div class="meta-card">
                    <div class="meta-value">{len(df.columns)}</div>
                    <div class="meta-label">Columns</div>
                </div>
                <div class="meta-card">
                    <div class="meta-value">{missing_total:,}</div>
                    <div class="meta-label">Missing Cells</div>
                    <div class="meta-sublabel">{missing_pct:.1f}% of all values</div>
                </div>
                <div class="meta-card">
                    <div class="meta-value">{dup_total:,}</div>
                    <div class="meta-label">Duplicate Rows</div>
                    <div class="meta-sublabel">{dup_pct:.1f}% of rows</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        action_cols = st.columns([1, 1, 1, 3])
        with action_cols[0]:
            if st.button("Upload Dataset", key="upload_again_btn", use_container_width=True):
                st.session_state["_trigger_upload"] = True
        with action_cols[1]:
            if st.button("Remove File", key="remove_dataset_btn", use_container_width=True):
                st.session_state["dataset"] = None
                st.session_state["raw_dataset"] = None
                st.session_state["cleaned_dataset"] = None
                st.session_state["dataset_name"] = None
                st.session_state["pending_cleaned_dataset"] = None
                st.session_state["pending_cleaning_operations"] = []
                st.session_state["dataset_approved"] = False
                st.success("Active dataset removed.")
                st.rerun()
        with action_cols[2]:
            if st.button("View Raw Dataset", key="view_raw_dataset_btn", use_container_width=True):
                st.session_state["_show_raw_preview"] = not st.session_state.get("_show_raw_preview", False)

        st.download_button(
            "Download Raw Dataset",
            data=to_csv_bytes(st.session_state["raw_dataset"]),
            file_name=f"{Path(name).stem}_raw.csv",
            mime="text/csv",
            use_container_width=False,
        )

        if st.session_state.get("_show_raw_preview"):
            st.markdown("#### Raw Dataset Preview")
            st.dataframe(st.session_state["raw_dataset"], use_container_width=True, hide_index=True)

        # --- Save Modified Dataset Panel ---
        st.markdown(
            """
            <div class="save-panel">
                <div class="save-title">Save Modified Dataset</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_save, col_msg = st.columns([1, 3])
        with col_save:
            save_clicked = st.button("Save to Processed", key="save_dataset_btn", use_container_width=True)

        if save_clicked:
            try:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_name = Path(name).stem
                save_name = f"{base_name}_processed_{timestamp}.csv"
                save_path = processed_dir / save_name
                df.to_csv(save_path, index=False)
                st.session_state["_save_msg"] = f"Saved to {save_path}"
                st.session_state["_save_success"] = True
            except Exception as exc:  # noqa: BLE001
                st.session_state["_save_msg"] = f"Save failed: {exc}"
                st.session_state["_save_success"] = False

        if st.session_state.get("_save_msg"):
            msg_class = "save-success" if st.session_state.get("_save_success") else "save-error"
            with col_msg:
                st.markdown(
                    f'<div class="save-msg {msg_class}">{st.session_state["_save_msg"]}</div>',
                    unsafe_allow_html=True,
                )

        st.markdown('<div class="preview-section"><div class="preview-title">Preview (first 10 rows)</div></div>', unsafe_allow_html=True)
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)


def render_placeholder_page(page_name: str) -> None:
    st.markdown(
        f"<h1 style='margin:0 0 1rem 0'>{page_name}</h1>",
        unsafe_allow_html=True,
    )
    st.info(f"The {page_name} module is unavailable until a dataset is loaded.")


def _build_default_repair_candidate(data: pd.DataFrame):
    quality = audit_quality(data)
    actions = {}
    if data.duplicated().any():
        actions["Dataset"] = "remove_duplicates"
    for column in quality.loc[quality["missing"] > 0, "column"]:
        actions[column] = (
            "fill_median"
            if pd.api.types.is_numeric_dtype(data[column])
            else "fill_mode"
        )
    na_values = detect_na_values(data)
    if not na_values.empty:
        for column in na_values["column"].drop_duplicates():
            actions[column] = "fill_mode"
    return repair_dataset(
        data,
        build_recommendations(quality, data),
        actions,
        return_operations=True,
    )


def _get_datasets():
    raw = st.session_state.get("raw_dataset")
    cleaned = st.session_state.get("cleaned_dataset")
    if raw is None:
        raw = st.session_state.get("dataset")
    if cleaned is None:
        cleaned = raw.copy() if raw is not None else None
    if raw is not None and not st.session_state.get("dataset_approved", False):
        pending = st.session_state.get("pending_cleaned_dataset")
        if pending is None:
            pending, operations = _build_default_repair_candidate(raw)
            st.session_state["pending_cleaned_dataset"] = pending.copy()
            st.session_state["pending_cleaning_operations"] = operations
        cleaned = pending
    return raw, cleaned


def _require_dataset():
    raw, cleaned = _get_datasets()
    if raw is None:
        st.warning("Upload a CSV, XLSX, or XLS dataset first.")
        if st.button("Go to Upload Dataset"):
            st.session_state["data_trust_page"] = "Upload Dataset"
            st.rerun()
        st.stop()
    return raw, cleaned


def _metric_cards(items):
    columns = st.columns(len(items))
    for column, (label, value) in zip(columns, items):
        with column:
            st.markdown(
                f"<div class='data-card status-box'><div class='metric-label'>{label}</div>"
                f"<div class='status-value'>{value}</div></div>",
                unsafe_allow_html=True,
            )


def render_dataset_overview():
    raw, _ = _require_dataset()
    profile = profile_dataset(raw)
    st.markdown("<h1>Dataset Overview</h1>", unsafe_allow_html=True)
    _metric_cards([
        ("Dataset", st.session_state.get("dataset_name", "dataset")),
        ("Rows", f"{profile['rows']:,}"),
        ("Columns", f"{profile['columns']:,}"),
        ("Missing", f"{profile['missing_cells']:,}"),
        ("Duplicates", f"{profile['duplicate_rows']:,}"),
        ("Zero Values", f"{profile['zero_cells']:,}"),
    ])
    st.markdown("#### Column Details")
    st.dataframe(get_column_stats(raw), use_container_width=True, hide_index=True)
    st.markdown("#### Data Types")
    st.dataframe(
        pd.DataFrame({"Column": raw.columns, "Data Type": [str(dtype) for dtype in raw.dtypes]}),
        use_container_width=True,
        hide_index=True,
    )


def render_quality_audit():
    raw, _ = _require_dataset()
    quality = audit_quality(raw)
    profile = profile_dataset(raw)
    na_values = detect_na_values(raw)
    st.markdown("<h1>Quality Audit</h1>", unsafe_allow_html=True)
    scores = compute_quality_score(raw)
    _metric_cards([
        ("Overall Quality", f"{scores['overall']:.1f}%"),
        ("Completeness", f"{scores['completeness']:.1f}%"),
        ("Uniqueness", f"{scores['uniqueness']:.1f}%"),
        ("Validity", f"{scores['validity']:.1f}%"),
        ("Consistency", f"{scores['consistency']:.1f}%"),
    ])
    st.dataframe(quality, use_container_width=True, hide_index=True)
    if not na_values.empty:
        st.markdown("#### Detected N/A Representations")
        st.dataframe(na_values, use_container_width=True, hide_index=True)
    st.markdown("#### Missing Values by Column")
    fig = px.bar(
        quality,
        x="column",
        y="missing",
        color="missing_pct",
        title="Missing values",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Duplicate Records")
    duplicates = raw[raw.duplicated(keep=False)]
    st.write(f"{profile['duplicate_rows']:,} duplicate rows; {len(duplicates):,} records involved.")
    if not duplicates.empty:
        st.dataframe(duplicates.head(500), use_container_width=True, hide_index=True)


def render_ml_risk_analysis():
    raw, _ = _require_dataset()
    risks = analyze_risks(raw)
    st.markdown("<h1>ML Risk Analysis</h1>", unsafe_allow_html=True)
    high = int((risks["severity"] == "High").sum())
    medium = int((risks["severity"] == "Medium").sum())
    low = int((risks["severity"] == "Low").sum())
    _metric_cards([("High Risks", high), ("Medium Risks", medium), ("Low Risks", low), ("Total Checks", len(risks))])
    st.dataframe(risks, use_container_width=True, hide_index=True)
    severity_order = ["Low", "Medium", "High"]
    risk_counts = (
        risks["severity"]
        .value_counts()
        .reindex(severity_order, fill_value=0)
        .rename_axis("Severity")
        .reset_index(name="Risks")
    )
    fig = px.bar(
        risk_counts,
        x="Severity",
        y="Risks",
        color="Severity",
        category_orders={"Severity": severity_order},
        title="Risk Count by Severity",
    )
    st.plotly_chart(fig, use_container_width=True)
    category_counts = risks.groupby("category", as_index=False).size().rename(columns={"size": "risks"})
    category_fig = px.bar(
        category_counts,
        x="category",
        y="risks",
        title="Risks by Category",
    )
    st.plotly_chart(category_fig, use_container_width=True)


def render_recommendations():
    raw, _ = _require_dataset()
    quality = audit_quality(raw)
    risks = analyze_risks(raw)
    recommendations = build_recommendations(quality, raw, risks)
    st.markdown("<h1>Recommendations</h1>", unsafe_allow_html=True)
    st.dataframe(recommendations, use_container_width=True, hide_index=True)
    st.markdown("#### Priority Summary")
    priority_counts = (
        recommendations["priority"]
        .value_counts()
        .rename_axis("Priority")
        .reset_index(name="Recommendations")
    )
    priority_fig = px.bar(
        priority_counts,
        x="Priority",
        y="Recommendations",
        color="Priority",
        title="Recommendations by Priority",
    )
    st.plotly_chart(priority_fig, use_container_width=True)
    issue_counts = (
        recommendations.groupby("issue", as_index=False)
        .size()
        .rename(columns={"size": "Recommendations"})
    )
    issue_fig = px.bar(
        issue_counts,
        x="issue",
        y="Recommendations",
        title="Recommendations by Issue",
    )
    st.plotly_chart(issue_fig, use_container_width=True)


def render_repair_approval():
    raw, cleaned = _require_dataset()
    quality = audit_quality(raw)
    st.markdown("<h1>Repair & Approval</h1>", unsafe_allow_html=True)
    actions = {}
    remove_duplicates = st.checkbox("Remove duplicate rows", value=raw.duplicated().any())
    if remove_duplicates:
        actions["Dataset"] = "remove_duplicates"

    missing_columns = quality.loc[quality["missing"] > 0, "column"].tolist()
    fill_missing = st.multiselect(
        "Fill missing values",
        missing_columns,
        default=missing_columns,
    )
    for column in fill_missing:
        actions[column] = "fill_median" if pd.api.types.is_numeric_dtype(raw[column]) else "fill_mode"

    replace_na_columns = detect_na_values(raw)["column"].drop_duplicates().tolist() if not detect_na_values(raw).empty else []
    replace_na = st.multiselect(
        "Replace textual N/A values",
        replace_na_columns,
        default=replace_na_columns,
    )
    for column in replace_na:
        actions[column] = "fill_mode"

    numeric_columns = raw.select_dtypes(include="number").columns.tolist()
    remove_outliers = st.multiselect("Remove IQR outliers", numeric_columns)
    for column in remove_outliers:
        actions[column] = "remove_outliers"

    drop_columns = st.multiselect("Remove unwanted columns", raw.columns.tolist())
    for column in drop_columns:
        actions[column] = "drop_column"

    preview_requested = st.button("Preview Changes")
    preview = cleaned
    if preview_requested or st.session_state.get("_repair_preview_active"):
        preview, operations = repair_dataset(
            raw,
            build_recommendations(quality, raw),
            actions,
            return_operations=True,
        )
        st.session_state["_repair_preview_active"] = True
        st.session_state["_repair_preview"] = preview
        st.session_state["_repair_operations"] = operations

    preview = st.session_state.get("_repair_preview")
    if preview is not None:
        st.markdown("#### Before and After")
        _metric_cards([
            ("Before Rows", f"{len(raw):,}"),
            ("After Rows", f"{len(preview):,}"),
            ("Before Columns", f"{len(raw.columns):,}"),
            ("After Columns", f"{len(preview.columns):,}"),
        ])
        st.markdown("##### Cleaning Operations")
        for operation in st.session_state.get("_repair_operations", []):
            st.write(f"- {operation}")
        st.dataframe(preview.head(500), use_container_width=True, hide_index=True)

    cols = st.columns(2)
    with cols[0]:
        if st.button("Apply Selected Repairs", use_container_width=True):
            preview = st.session_state.get("_repair_preview")
            if preview is None:
                preview, operations = repair_dataset(
                    raw,
                    build_recommendations(quality, raw),
                    actions,
                    return_operations=True,
                )
            else:
                operations = st.session_state.get("_repair_operations", [])
            st.session_state["pending_cleaned_dataset"] = preview.copy()
            st.session_state["pending_cleaning_operations"] = operations
            st.session_state["dataset_approved"] = False
            st.success("Repairs are staged for approval. The approved comparison data has not changed yet.")
    with cols[1]:
        if st.button("Approve Cleaned Dataset", use_container_width=True):
            pending = st.session_state.get("pending_cleaned_dataset")
            if pending is None:
                st.error("Preview and apply selected repairs before approving the cleaned dataset.")
            else:
                st.session_state["cleaned_dataset"] = pending.copy()
                st.session_state["cleaning_operations"] = st.session_state.get(
                    "pending_cleaning_operations", []
                )
                st.session_state["dataset_approved"] = True
                st.success("Cleaned dataset approved. Re-audit and comparison pages now show the approved result.")


def render_re_audit():
    raw, cleaned = _require_dataset()
    st.markdown("<h1>Re-Audit</h1>", unsafe_allow_html=True)
    if not st.session_state.get("dataset_approved", False):
        st.info("The after values show suggested repairs and remain a preview until approved on Repair & Approval.")
    original_scores = compute_quality_score(raw)
    cleaned_scores = compute_quality_score(cleaned)
    original_profile = profile_dataset(raw)
    cleaned_profile = profile_dataset(cleaned)
    _metric_cards([
        ("Original Quality", f"{original_scores['overall']:.1f}%"),
        ("Cleaned Quality", f"{cleaned_scores['overall']:.1f}%"),
        ("Missing: Before", f"{original_profile['missing_cells']:,}"),
        ("Missing: After", f"{cleaned_profile['missing_cells']:,}"),
    ])
    comparison = pd.DataFrame([
        {"Metric": "Missing values", "Before": original_profile["missing_cells"], "After": cleaned_profile["missing_cells"]},
        {"Metric": "Duplicate rows", "Before": original_profile["duplicate_rows"], "After": cleaned_profile["duplicate_rows"]},
        {"Metric": "Zero values", "Before": original_profile["zero_cells"], "After": cleaned_profile["zero_cells"]},
        {"Metric": "Quality score", "Before": original_scores["overall"], "After": cleaned_scores["overall"]},
    ])
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    fig = px.bar(comparison, x="Metric", y=["Before", "After"], barmode="group")
    st.plotly_chart(fig, use_container_width=True)


def render_before_after():
    raw, cleaned = _require_dataset()
    comparison = compare_datasets(raw, cleaned)
    st.markdown("<h1>Before vs After</h1>", unsafe_allow_html=True)
    if not st.session_state.get("dataset_approved", False):
        st.info("The after column shows suggested repairs: detected missing values are imputed and duplicate rows are removed. Approve this preview on Repair & Approval to finalize it.")
    before_profile = profile_dataset(raw)
    after_profile = profile_dataset(cleaned)
    _metric_cards([
        ("Missing Cells", f"{before_profile['missing_cells']:,} → {after_profile['missing_cells']:,}"),
        ("Duplicate Rows", f"{before_profile['duplicate_rows']:,} → {after_profile['duplicate_rows']:,}"),
        ("Missing %", f"{before_profile['missing_pct']:.2f}% → {after_profile['missing_pct']:.2f}%"),
        ("Duplicate %", f"{before_profile['duplicate_pct']:.2f}% → {after_profile['duplicate_pct']:.2f}%"),
    ])
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    chart_data = comparison[comparison["metric"].isin(["Rows", "Columns", "Missing cells", "Duplicate rows", "Zero cells"])]
    fig = px.bar(chart_data, x="metric", y=["before", "after"], barmode="group")
    st.plotly_chart(fig, use_container_width=True)


def render_ml_impact():
    raw, cleaned = _require_dataset()
    original_scores = compute_quality_score(raw)
    cleaned_scores = compute_quality_score(cleaned)
    target = st.selectbox("Optional target column", [None] + cleaned.columns.tolist())
    evaluation = evaluate_model(cleaned, target)
    st.markdown("<h1>ML Impact</h1>", unsafe_allow_html=True)
    _metric_cards([
        ("Dataset Readiness", f"{cleaned_scores['overall']:.1f}%"),
        ("Completeness Gain", f"{cleaned_scores['completeness'] - original_scores['completeness']:.1f} pts"),
        ("Uniqueness Gain", f"{cleaned_scores['uniqueness'] - original_scores['uniqueness']:.1f} pts"),
        ("Model Status", evaluation["status"]),
        ("Accuracy", evaluation["accuracy"] if evaluation["accuracy"] is not None else "Not trained"),
    ])
    st.caption("Accuracy is reported only after an actual model is trained and evaluated.")


def render_trustworthiness():
    raw, cleaned = _require_dataset()
    scores = compute_quality_score(cleaned)
    st.markdown("<h1>Trustworthiness</h1>", unsafe_allow_html=True)
    _metric_cards([
        ("Completeness", f"{scores['completeness']:.1f}%"),
        ("Consistency", f"{scores['consistency']:.1f}%"),
        ("Validity", f"{scores['validity']:.1f}%"),
        ("Uniqueness", f"{scores['uniqueness']:.1f}%"),
        ("Reliability", f"{scores['reliability']:.1f}%"),
        ("Overall", f"{scores['overall']:.1f}%"),
    ])
    chart = px.bar(
        pd.DataFrame({"Dimension": list(scores)[:-1], "Score": list(scores.values())[:-1]}),
        x="Dimension",
        y="Score",
        range_y=[0, 100],
    )
    st.plotly_chart(chart, use_container_width=True)


def render_benchmark():
    raw, cleaned = _require_dataset()
    before = compute_quality_score(raw)
    after = compute_quality_score(cleaned)
    before_profile = profile_dataset(raw)
    after_profile = profile_dataset(cleaned)
    benchmark = pd.DataFrame([
        {"Metric": "Overall quality", "Raw": before["overall"], "Cleaned": after["overall"]},
        {"Metric": "Missing %", "Raw": before_profile["missing_pct"], "Cleaned": after_profile["missing_pct"]},
        {"Metric": "Duplicate %", "Raw": before_profile["duplicate_pct"], "Cleaned": after_profile["duplicate_pct"]},
        {"Metric": "Zero %", "Raw": before_profile["zero_pct"], "Cleaned": after_profile["zero_pct"]},
    ])
    st.markdown("<h1>Benchmark</h1>", unsafe_allow_html=True)
    if not st.session_state.get("dataset_approved", False):
        st.info("Cleaned values are a suggested preview until you approve the dataset.")
    st.dataframe(benchmark, use_container_width=True, hide_index=True)
    fig = px.bar(benchmark, x="Metric", y=["Raw", "Cleaned"], barmode="group")
    st.plotly_chart(fig, use_container_width=True)


def _create_pdf(report):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50
    pdf.setTitle("DataTrust AI Final Report")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "DataTrust AI - Dataset Quality Report")
    y -= 35
    pdf.setFont("Helvetica", 10)
    sections = [
        ("Uploaded dataset", report["dataset_info"]),
        ("Original statistics", report["original_stats"]),
        ("Cleaned statistics", report["cleaned_stats"]),
        ("Original quality scores", report["original_quality_scores"]),
        ("Cleaned quality scores", report["cleaned_quality_scores"]),
        ("Improvement", report["improvement"]),
        ("Before-and-after comparison", report["comparison"]),
        ("Quality audit", report["quality_audit"]),
        ("ML risk analysis", report["ml_risks"]),
        ("Recommendations", report["recommendations"]),
        ("ML evaluation", report["model_evaluation"]),
        ("Applied cleaning operations", report["applied_actions"]),
    ]
    for title, content in sections:
        if y < 70:
            pdf.showPage()
            y = height - 50
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, title)
        y -= 18
        pdf.setFont("Helvetica", 9)
        if isinstance(content, dict):
            lines = [f"{key}: {value}" for key, value in content.items()]
        elif isinstance(content, list):
            lines = [
                " | ".join(f"{key}: {value}" for key, value in item.items())
                if isinstance(item, dict)
                else str(item)
                for item in content
            ]
        else:
            lines = [str(content)]
        for line in lines:
            for chunk in (line[i:i+100] for i in range(0, len(line), 100)):
                if y < 40:
                    pdf.showPage()
                    y = height - 50
                pdf.drawString(55, y, chunk)
                y -= 13
        y -= 8
    if y < 150:
        pdf.showPage()
        y = height - 50
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Quality score comparison")
    y -= 22
    score_keys = ["completeness", "uniqueness", "validity", "consistency", "reliability", "overall"]
    before_scores = report["original_quality_scores"]
    after_scores = report["cleaned_quality_scores"]
    chart_left, chart_width, bar_height = 145, 300, 11
    for key in score_keys:
        pdf.setFont("Helvetica", 9)
        pdf.drawString(50, y, key.title())
        for offset, score_set, color in (
            (0, before_scores, (0.95, 0.55, 0.2)),
            (bar_height + 3, after_scores, (0.15, 0.65, 0.48)),
        ):
            pdf.setFillColorRGB(*color)
            pdf.rect(chart_left, y - offset, chart_width * score_set[key] / 100, bar_height, fill=1, stroke=0)
            pdf.setFillColorRGB(0, 0, 0)
            pdf.setFont("Helvetica", 7)
            pdf.drawString(chart_left + chart_width * score_set[key] / 100 + 4, y - offset + 2, f"{score_set[key]:.1f}%")
        y -= bar_height * 2 + 12

    report_risks = pd.DataFrame(report["ml_risks"])
    report_recommendations = pd.DataFrame(report["recommendations"])
    for title, column, frame, categories in (
        ("ML risks by severity", "severity", report_risks, ["Low", "Medium", "High"]),
        ("Recommendations by priority", "priority", report_recommendations, ["Low", "Medium", "High"]),
    ):
        if y < 135:
            pdf.showPage()
            y = height - 50
        y -= 10
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, title)
        y -= 18
        counts = frame[column].value_counts().to_dict() if column in frame else {}
        max_count = max([int(counts.get(category, 0)) for category in categories] + [1])
        for category in categories:
            count = int(counts.get(category, 0))
            pdf.setFont("Helvetica", 9)
            pdf.drawString(55, y, category)
            pdf.setFillColorRGB(0.23, 0.51, 0.96)
            pdf.rect(145, y - 2, 280 * count / max_count, 10, fill=1, stroke=0)
            pdf.setFillColorRGB(0, 0, 0)
            pdf.drawString(435, y, str(count))
            y -= 16
    pdf.save()
    buffer.seek(0)
    return buffer.getvalue()


def render_final_report():
    raw, cleaned = _require_dataset()
    quality = audit_quality(raw)
    risks = analyze_risks(raw)
    recommendations = build_recommendations(quality, raw, risks)
    report_operations = st.session_state.get(
        "cleaning_operations"
        if st.session_state.get("dataset_approved", False)
        else "pending_cleaning_operations",
        [],
    )
    target = st.selectbox("Target column for model check", [None] + cleaned.columns.tolist())
    report = generate_report_data(
        raw,
        cleaned,
        quality,
        risks,
        recommendations,
        report_operations,
        target,
    )
    report["dataset_info"]["original_name"] = st.session_state.get("dataset_name", "dataset")
    report["dataset_info"]["approval_status"] = (
        "Approved" if st.session_state.get("dataset_approved", False) else "Preview - pending approval"
    )
    st.markdown("<h1>Final Report</h1>", unsafe_allow_html=True)
    if not st.session_state.get("dataset_approved", False):
        st.info("The report compares the raw dataset with suggested repairs. Approve them on Repair & Approval before downloading the cleaned dataset.")
    _metric_cards([
        ("Original Quality", f"{report['original_quality_scores']['overall']:.1f}%"),
        ("Cleaned Quality", f"{report['cleaned_quality_scores']['overall']:.1f}%"),
        ("Quality Improvement", f"{report['improvement']['overall']:.1f} pts"),
        ("Operations", len(report["applied_actions"])),
    ])
    st.markdown("#### Recommendations")
    st.dataframe(recommendations, use_container_width=True, hide_index=True)
    recommendation_counts = (
        recommendations["priority"]
        .value_counts()
        .rename_axis("Priority")
        .reset_index(name="Recommendations")
    )
    recommendation_fig = px.bar(
        recommendation_counts,
        x="Priority",
        y="Recommendations",
        color="Priority",
        title="Recommendations by Priority",
    )
    st.plotly_chart(recommendation_fig, use_container_width=True)
    st.markdown("#### ML Risk Analysis")
    st.dataframe(risks, use_container_width=True, hide_index=True)
    risk_counts = (
        risks["severity"]
        .value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
        .rename_axis("Severity")
        .reset_index(name="Risks")
    )
    risk_fig = px.bar(
        risk_counts,
        x="Severity",
        y="Risks",
        color="Severity",
        category_orders={"Severity": ["Low", "Medium", "High"]},
        title="Risks by Severity",
    )
    st.plotly_chart(risk_fig, use_container_width=True)
    st.markdown("#### Before-and-After Comparison")
    st.dataframe(pd.DataFrame(report["comparison"]), use_container_width=True, hide_index=True)
    quality_chart = pd.DataFrame(
        {
            "Dimension": list(report["original_quality_scores"]),
            "Raw": list(report["original_quality_scores"].values()),
            "Cleaned": list(report["cleaned_quality_scores"].values()),
        }
    )
    quality_fig = px.bar(
        quality_chart,
        x="Dimension",
        y=["Raw", "Cleaned"],
        barmode="group",
        title="Raw vs Cleaned Quality Scores",
    )
    st.plotly_chart(quality_fig, use_container_width=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "Download PDF Report",
            data=_create_pdf(report),
            file_name="datatrust_final_report.pdf",
            mime="application/pdf",
        )
    if st.session_state.get("dataset_approved", False):
        with col2:
            st.download_button(
                "Download Cleaned CSV",
                data=to_csv_bytes(cleaned),
                file_name="cleaned_dataset.csv",
                mime="text/csv",
            )
        with col3:
            st.download_button(
                "Download Cleaned Excel",
                data=to_excel_bytes(cleaned),
                file_name="cleaned_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )


def render_about():
    st.markdown("<h1>About DataTrust AI</h1>", unsafe_allow_html=True)
    st.write(
        "DataTrust AI audits uploaded datasets, identifies quality and machine-learning risks, "
        "supports human-approved cleaning, and compares raw with cleaned data using actual statistics."
    )


def render_data_trust_page(page_name: str) -> None:
    key = DATA_TRUST_PAGES.get(page_name)
    renderers = {
        "upload_dataset": render_upload_dataset_page,
        "dataset_overview": render_dataset_overview,
        "quality_audit": render_quality_audit,
        "ml_risk_analysis": render_ml_risk_analysis,
        "recommendations": render_recommendations,
        "repair_approval": render_repair_approval,
        "re_audit": render_re_audit,
        "before_after": render_before_after,
        "ml_impact": render_ml_impact,
        "trustworthiness": render_trustworthiness,
        "benchmark": render_benchmark,
        "final_report": render_final_report,
        "about": render_about,
    }
    renderer = renderers.get(key)
    if renderer:
        renderer()
    else:
        render_placeholder_page(page_name)
