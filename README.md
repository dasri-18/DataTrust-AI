# DataTrust AI

DataTrust AI is a B.Tech final-year project that combines dataset auditing, anomaly detection, explainable recommendations, human-in-the-loop repair, and trustworthiness assessment for machine learning workflows.

## Project overview

The system helps users:
- upload and inspect a dataset,
- profile its structure and quality,
- detect data-quality issues and potential ML risks,
- review explainable recommendations,
- approve or reject repair actions,
- re-audit the repaired data,
- compare before-vs-after outcomes,
- evaluate downstream ML performance,
- export reports and datasets.

## Tested environment

- Python: 3.14.4

## Tech stack

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- SciPy
- Plotly
- Matplotlib
- imbalanced-learn
- ReportLab

The project also acknowledges the broader ecosystem of dataset quality tools such as Great Expectations, Evidently, Deepchecks, and Cleanlab. DataTrust AI is designed as an integrated academic workflow rather than a replacement for these tools.

## Project architecture

```text
DataTrust-AI/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── assets/
├── data/
├── reports/
├── src/
│   ├── __init__.py
│   ├── ui/
│   ├── profiling/
│   ├── quality/
│   ├── anomaly/
│   ├── imbalance/
│   ├── leakage/
│   ├── recommendations/
│   ├── repair/
│   ├── trust/
│   ├── evaluation/
│   ├── reporting/
│   └── utils/
├── tests/
└── .venv/
```

## Installation

1. Open the project folder.
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
3. Activate the environment:
   - Windows PowerShell:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - Command Prompt:
     ```bat
     .venv\Scripts\activate.bat
     ```
4. Install dependencies:
   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Project workflow

Upload dataset → Profile dataset → Audit quality → Analyze ML risks → Review recommendations → Preview and apply selected repairs → Approve cleaned dataset → Re-audit → Compare before/after → Validate ML impact → Generate final report.

The Before vs After and Re-Audit pages compare the untouched raw dataset with a suggested repair preview, then with the approved cleaned dataset. Missing and duplicate counts reach zero in the preview when those repairs can be applied; the raw dataset stays unchanged, and cleaned exports are available after approval.

## Current implementation status

The MVP workflow is now functional:

- CSV and Excel dataset upload.
- Dataset overview with row, column, missing-value, and duplicate counts.
- Column-level quality audit.
- Structural risk detection for missing values, duplicates, and constant columns.
- Explainable repair recommendations.
- Human approval before missing-value imputation and duplicate removal.
- Recommendation-priority and ML-risk charts.
- Re-audit and before-vs-after comparison.
- Baseline classification evaluation with a selectable target column.
- CSV and Excel dataset exports, plus a downloadable PDF report with analysis charts.
- Collapsible Streamlit sidebar with a visible expand control.

## Remaining development

The following advanced tasks are still planned:

- Dedicated anomaly detection and outlier scoring.
- Advanced target-aware leakage analysis and anomaly scoring.
- Rich trustworthiness scoring and benchmark datasets.
- HTML report generation and persisted project sessions.
- Automated tests and production-grade validation for larger datasets.

The logo is intentionally omitted until the final branding asset is available.
