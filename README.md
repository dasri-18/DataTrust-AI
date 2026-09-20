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

Upload dataset → Profile dataset → Audit quality → Analyze ML risks → Review recommendations → Approve repair → Re-audit → Compare before/after → Validate ML impact → Generate final report.

## Note on branding

The project expects a logo file at `assets/logo.png`. If the logo is not present yet, place it there before the final demonstration.

## Future development

The current foundation is intentionally limited to the Task 1 UI and modular project skeleton. Later tasks will add dataset upload, profiling, quality checks, anomaly detection, repair approval, ML validation, benchmarking, and PDF reporting.
