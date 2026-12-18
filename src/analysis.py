from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Any, Literal

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import zscore
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.multiclass import type_of_target


@dataclass
class AuditResult:
    profile: dict[str, Any]
    quality: pd.DataFrame
    risks: pd.DataFrame
    recommendations: pd.DataFrame


def load_dataset(uploaded_file: Any) -> pd.DataFrame:
    name = getattr(uploaded_file, "name", "dataset.csv").lower()
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    return pd.read_csv(uploaded_file)


def profile_dataset(data: pd.DataFrame) -> dict[str, Any]:
    numeric = data.select_dtypes(include=np.number).columns.tolist()
    categorical = data.select_dtypes(exclude=np.number).columns.tolist()
    total_cells = len(data) * len(data.columns)
    missing_cells = int(data.isna().sum().sum())
    duplicate_rows = int(data.duplicated().sum())
    zero_cells = int((data.select_dtypes(include=np.number) == 0).sum().sum())
    na_cells = int(data.isna().sum().sum())

    dtype_info = {}
    for col in data.columns:
        dtype_info[col] = str(data[col].dtype)

    return {
        "rows": int(len(data)),
        "columns": int(len(data.columns)),
        "missing_cells": missing_cells,
        "missing_pct": round(missing_cells / total_cells * 100, 2) if total_cells > 0 else 0,
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": round(duplicate_rows / len(data) * 100, 2) if len(data) > 0 else 0,
        "zero_cells": zero_cells,
        "zero_pct": round(zero_cells / total_cells * 100, 2) if total_cells > 0 else 0,
        "na_cells": na_cells,
        "na_pct": round(na_cells / total_cells * 100, 2) if total_cells > 0 else 0,
        "numeric_columns": numeric,
        "categorical_columns": categorical,
        "dtypes": dtype_info,
        "memory_mb": round(float(data.memory_usage(deep=True).sum() / 1_048_576), 3),
        "total_cells": total_cells,
    }


def audit_quality(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    total = max(len(data), 1)
    for column in data.columns:
        missing = int(data[column].isna().sum())
        unique = int(data[column].nunique(dropna=True))
        zeros = 0
        if pd.api.types.is_numeric_dtype(data[column]):
            zeros = int((data[column] == 0).sum())
        na_count = int(data[column].isna().sum())
        is_constant = unique <= 1

        # Detect inconsistent data types in object columns
        inconsistent_dtype = False
        if data[column].dtype == 'object':
            non_null = data[column].dropna()
            if len(non_null) > 0:
                types = non_null.apply(type).unique()
                if len(types) > 1:
                    inconsistent_dtype = True

        rows.append(
            {
                "column": column,
                "dtype": str(data[column].dtype),
                "missing": missing,
                "missing_pct": round(missing / total * 100, 2),
                "zeros": zeros,
                "zeros_pct": round(zeros / total * 100, 2),
                "na_count": na_count,
                "na_pct": round(na_count / total * 100, 2),
                "unique": unique,
                "constant": is_constant,
                "inconsistent_dtype": inconsistent_dtype,
            }
        )
    return pd.DataFrame(rows)


def analyze_risks(data: pd.DataFrame) -> pd.DataFrame:
    risks = []
    duplicate_count = int(data.duplicated().sum())
    if duplicate_count:
        severity = "High" if duplicate_count / max(len(data), 1) >= 0.1 else "Medium"
        risks.append({
            "risk": "Duplicate rows",
            "severity": severity,
            "evidence": f"{duplicate_count} duplicate rows ({duplicate_count/len(data)*100:.1f}%)",
            "category": "Data Integrity"
        })

    missing_total = int(data.isna().sum().sum())
    total_cells = len(data) * len(data.columns)
    if missing_total:
        severity = "High" if missing_total / total_cells >= 0.2 else "Medium"
        risks.append({
            "risk": "Missing values",
            "severity": severity,
            "evidence": f"{missing_total} missing cells ({missing_total/total_cells*100:.1f}% of dataset)",
            "category": "Data Completeness"
        })

    for column in data.columns:
        missing = int(data[column].isna().sum())
        if missing:
            severity = "High" if missing / max(len(data), 1) >= 0.2 else "Medium"
            risks.append({
                "risk": f"Missing values in '{column}'",
                "severity": severity,
                "evidence": f"{missing} missing ({missing/len(data)*100:.1f}%)",
                "category": "Data Completeness"
            })

        if data[column].nunique(dropna=True) <= 1:
            risks.append({
                "risk": f"Constant feature: '{column}'",
                "severity": "Medium",
                "evidence": f"Only {data[column].nunique(dropna=True)} unique value(s)",
                "category": "Feature Quality"
            })

        if pd.api.types.is_numeric_dtype(data[column]):
            # Check for outliers using IQR
            q1 = data[column].quantile(0.25)
            q3 = data[column].quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                outliers = data[(data[column] < q1 - 1.5 * iqr) | (data[column] > q3 + 1.5 * iqr)]
                if len(outliers) > 0:
                    severity = "High" if len(outliers) / len(data) >= 0.05 else "Medium"
                    risks.append({
                        "risk": f"Outliers in '{column}'",
                        "severity": severity,
                        "evidence": f"{len(outliers)} outliers detected (IQR method)",
                        "category": "Data Distribution"
                    })

            # Check for high zero percentage
            zeros = int((data[column] == 0).sum())
            if zeros / max(len(data), 1) >= 0.5:
                risks.append({
                    "risk": f"High zero percentage in '{column}'",
                    "severity": "Medium",
                    "evidence": f"{zeros} zeros ({zeros/len(data)*100:.1f}%)",
                    "category": "Feature Quality"
                })

    # Check class imbalance if there's a likely target column
    for column in data.columns:
        if data[column].dtype == 'object' or data[column].nunique() < 20:
            unique_vals = data[column].nunique()
            if 2 <= unique_vals <= 10:
                value_counts = data[column].value_counts()
                if value_counts.min() / value_counts.max() < 0.1:
                    risks.append({
                        "risk": f"Class imbalance in '{column}'",
                        "severity": "Medium",
                        "evidence": f"Minority class: {value_counts.min()} ({value_counts.min()/len(data)*100:.1f}%)",
                        "category": "Class Balance"
                    })

    # Check for high correlation between numeric features
    numeric_data = data.select_dtypes(include=np.number)
    if len(numeric_data.columns) >= 2:
        corr_matrix = numeric_data.corr().abs()
        high_corr_pairs = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                if corr_matrix.iloc[i, j] >= 0.9:
                    high_corr_pairs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_matrix.iloc[i, j]))
        if high_corr_pairs:
            for col1, col2, corr in high_corr_pairs:
                risks.append({
                    "risk": f"High correlation between '{col1}' and '{col2}'",
                    "severity": "Medium",
                    "evidence": f"Correlation: {corr:.2f}",
                    "category": "Feature Redundancy"
                })

    # Check for data leakage indicators (target-like columns with too high correlation)
    if len(numeric_data.columns) >= 2:
        for col in numeric_data.columns:
            other_cols = [c for c in numeric_data.columns if c != col]
            if other_cols:
                max_corr = corr_matrix.loc[col, other_cols].max()
                if max_corr >= 0.95:
                    risks.append({
                        "risk": f"Potential data leakage in '{col}'",
                        "severity": "High",
                        "evidence": f"Very high correlation ({max_corr:.2f}) with other features",
                        "category": "Data Leakage"
                    })

    if not risks:
        risks.append({
            "risk": "No obvious structural risks",
            "severity": "Low",
            "evidence": "Basic checks passed",
            "category": "General"
        })

    return pd.DataFrame(risks)


def build_recommendations(quality: pd.DataFrame, data: pd.DataFrame, risks: pd.DataFrame = None) -> pd.DataFrame:
    recommendations = []

    for row in quality.to_dict("records"):
        if row["missing"] > 0:
            action = "Fill numeric values with median" if pd.api.types.is_numeric_dtype(data[row["column"]]) else "Fill categorical values with mode"
            recommendations.append({
                "column": row["column"],
                "issue": "Missing values",
                "action": action,
                "reason": f"{row['missing']} missing values ({row['missing_pct']:.1f}%)",
                "status": "Pending",
                "priority": "High" if row["missing_pct"] >= 20 else "Medium"
            })

        if row["zeros"] > 0 and pd.api.types.is_numeric_dtype(data[row["column"]]):
            recommendations.append({
                "column": row["column"],
                "issue": "Zero values",
                "action": "Review zero values for validity",
                "reason": f"{row['zeros']} zero values ({row['zeros_pct']:.1f}%)",
                "status": "Pending",
                "priority": "Medium"
            })

        if row["constant"]:
            recommendations.append({
                "column": row["column"],
                "issue": "Constant column",
                "action": "Review and remove constant column",
                "reason": f"Only {row['unique']} unique value(s)",
                "status": "Pending",
                "priority": "High"
            })

        if row["inconsistent_dtype"]:
            recommendations.append({
                "column": row["column"],
                "issue": "Inconsistent data types",
                "action": "Standardize data type",
                "reason": "Multiple data types detected in column",
                "status": "Pending",
                "priority": "High"
            })

    if int(data.duplicated().sum()) > 0:
        dup_count = int(data.duplicated().sum())
        recommendations.append({
            "column": "Dataset",
            "issue": "Duplicate rows",
            "action": "Remove duplicate rows",
            "reason": f"{dup_count} duplicate rows",
            "status": "Pending",
            "priority": "High"
        })

    if risks is not None:
        for _, risk in risks.iterrows():
            if "Outliers" in risk["risk"]:
                col = risk["risk"].split("'")[1] if "'" in risk["risk"] else "Unknown"
                recommendations.append({
                    "column": col,
                    "issue": "Outliers",
                    "action": "Investigate and handle outliers",
                    "reason": risk["evidence"],
                    "status": "Pending",
                    "priority": "Medium"
                })
            elif "Class imbalance" in risk["risk"]:
                col = risk["risk"].split("'")[1] if "'" in risk["risk"] else "Unknown"
                recommendations.append({
                    "column": col,
                    "issue": "Class imbalance",
                    "action": "Consider resampling or class weights",
                    "reason": risk["evidence"],
                    "status": "Pending",
                    "priority": "Medium"
                })
            elif "High correlation" in risk["risk"]:
                recommendations.append({
                    "column": "Features",
                    "issue": "High correlation",
                    "action": "Consider feature selection or dimensionality reduction",
                    "reason": risk["evidence"],
                    "status": "Pending",
                    "priority": "Low"
                })
            elif "data leakage" in risk["risk"].lower():
                col = risk["risk"].split("'")[1] if "'" in risk["risk"] else "Unknown"
                recommendations.append({
                    "column": col,
                    "issue": "Potential data leakage",
                    "action": "Investigate and remove if confirmed",
                    "reason": risk["evidence"],
                    "status": "Pending",
                    "priority": "High"
                })

    if not recommendations:
        recommendations.append({
            "column": "Dataset",
            "issue": "None",
            "action": "No repair required",
            "reason": "All checks passed",
            "status": "Complete",
            "priority": "Low"
        })

    return pd.DataFrame(recommendations)


def repair_dataset(
    data: pd.DataFrame,
    recommendations: pd.DataFrame,
    actions: dict[str, str] = None,
    return_operations: bool = False,
):
    """Apply selected repairs to the dataset.

    Args:
        data: Original DataFrame
        recommendations: DataFrame with recommendations
        actions: Dict mapping column -> action to take.
                 Actions: 'remove_duplicates', 'fill_median', 'fill_mode',
                 'drop_column', 'remove_outliers', 'none'

    Returns:
        Repaired DataFrame
    """
    repaired = data.copy()
    applied_actions = []

    use_recommendations = actions is None
    if actions is None:
        actions = {}

    # Handle dataset-level actions
    if actions.get("Dataset") == "remove_duplicates" or (
        use_recommendations
        and "Remove duplicate rows" in recommendations["action"].values
    ):
        dup_before = len(repaired)
        repaired = repaired.drop_duplicates().reset_index(drop=True)
        dup_after = len(repaired)
        applied_actions.append(f"Removed {dup_before - dup_after} duplicate rows")

    # Handle column-level actions
    for column in repaired.columns:
        action = actions.get(column, "none")

        if action == "drop_column":
            repaired = repaired.drop(columns=[column])
            applied_actions.append(f"Dropped column '{column}'")
            continue

        if action == "remove_outliers" and pd.api.types.is_numeric_dtype(repaired[column]):
            q1 = repaired[column].quantile(0.25)
            q3 = repaired[column].quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                before = len(repaired)
                repaired = repaired[(repaired[column] >= q1 - 1.5 * iqr) & (repaired[column] <= q3 + 1.5 * iqr)].reset_index(drop=True)
                applied_actions.append(f"Removed {before - len(repaired)} outliers from '{column}'")

        if action == "fill_mode" and pd.api.types.is_object_dtype(repaired[column]):
            na_patterns = {"n/a", "na", "nan", "none", "null", "-", "?", "missing", "unknown", "nil"}
            normalized = repaired[column].astype("string").str.strip().str.lower()
            pattern_count = int(normalized.isin(na_patterns).sum())
            if pattern_count:
                repaired[column] = repaired[column].where(~normalized.isin(na_patterns))
                applied_actions.append(f"Replaced {pattern_count} N/A representations in '{column}'")

        if repaired[column].isna().any():
            if action == "fill_median" or (
                use_recommendations
                and action == "none"
                and pd.api.types.is_numeric_dtype(repaired[column])
            ):
                repaired[column] = repaired[column].fillna(repaired[column].median())
                applied_actions.append(f"Filled missing values in '{column}' with median")
            elif action == "fill_mode" or (
                use_recommendations
                and action == "none"
                and not pd.api.types.is_numeric_dtype(repaired[column])
            ):
                mode = repaired[column].mode(dropna=True)
                repaired[column] = repaired[column].fillna(mode.iloc[0] if not mode.empty else "Unknown")
                applied_actions.append(f"Filled missing values in '{column}' with mode")

    if return_operations:
        return repaired, applied_actions
    return repaired


def compare_datasets(before: pd.DataFrame, after: pd.DataFrame) -> pd.DataFrame:
    before_profile = profile_dataset(before)
    after_profile = profile_dataset(after)
    return pd.DataFrame(
        [
            {"metric": "Rows", "before": before_profile["rows"], "after": after_profile["rows"], "change": after_profile["rows"] - before_profile["rows"]},
            {"metric": "Columns", "before": before_profile["columns"], "after": after_profile["columns"], "change": after_profile["columns"] - before_profile["columns"]},
            {"metric": "Missing cells", "before": before_profile["missing_cells"], "after": after_profile["missing_cells"], "change": after_profile["missing_cells"] - before_profile["missing_cells"]},
            {"metric": "Missing %", "before": before_profile["missing_pct"], "after": after_profile["missing_pct"], "change": after_profile["missing_pct"] - before_profile["missing_pct"]},
            {"metric": "Duplicate rows", "before": before_profile["duplicate_rows"], "after": after_profile["duplicate_rows"], "change": after_profile["duplicate_rows"] - before_profile["duplicate_rows"]},
            {"metric": "Duplicate %", "before": before_profile["duplicate_pct"], "after": after_profile["duplicate_pct"], "change": after_profile["duplicate_pct"] - before_profile["duplicate_pct"]},
            {"metric": "Zero cells", "before": before_profile["zero_cells"], "after": after_profile["zero_cells"], "change": after_profile["zero_cells"] - before_profile["zero_cells"]},
            {"metric": "Zero %", "before": before_profile["zero_pct"], "after": after_profile["zero_pct"], "change": after_profile["zero_pct"] - before_profile["zero_pct"]},
        ]
    )


def evaluate_model(data: pd.DataFrame, target: str | None = None) -> dict[str, Any]:
    if len(data) < 10:
        return {"status": "Insufficient rows for evaluation", "accuracy": None}
    target = target or data.columns[-1]
    if target not in data or data[target].nunique(dropna=True) < 2 or type_of_target(data[target].dropna()) not in {"binary", "multiclass"}:
        return {"status": "Choose a categorical target with at least two classes", "accuracy": None}
    usable = data.loc[data[target].notna()].copy()
    labels = usable[target]
    class_counts = labels.value_counts()
    if class_counts.min() < 2:
        rare_classes = ", ".join(str(value) for value in class_counts[class_counts < 2].index.tolist())
        return {"status": f"Each target class needs at least 2 rows. Rare classes: {rare_classes}", "accuracy": None, "target": target}
    if len(usable) < 10:
        return {"status": "Insufficient complete rows for evaluation", "accuracy": None, "target": target}
    features = usable.drop(columns=[target])
    numeric = features.select_dtypes(include=np.number).columns
    categorical = features.select_dtypes(exclude=np.number).columns
    transformer = ColumnTransformer([
        ("numeric", Pipeline([("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("categorical", Pipeline([("fill", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore"))]), categorical),
    ])
    model = Pipeline([("features", transformer), ("classifier", LogisticRegression(max_iter=500))])
    try:
        x_train, x_test, y_train, y_test = train_test_split(features, labels, test_size=0.25, random_state=42, stratify=labels)
        model.fit(x_train, y_train)
        accuracy = round(float(model.score(x_test, y_test)), 4)
    except ValueError as error:
        return {"status": f"Evaluation unavailable: {error}", "accuracy": None, "target": target}
    return {"status": "Evaluation complete", "accuracy": accuracy, "target": target}


def to_csv_bytes(data: pd.DataFrame) -> bytes:
    buffer = BytesIO()
    data.to_csv(buffer, index=False)
    return buffer.getvalue()


def to_excel_bytes(data: pd.DataFrame) -> bytes:
    buffer = BytesIO()
    data.to_excel(buffer, index=False, engine='openpyxl')
    return buffer.getvalue()


def compute_quality_score(data: pd.DataFrame) -> dict[str, float]:
    """Compute comprehensive quality scores."""
    profile = profile_dataset(data)

    completeness = 100 - profile["missing_pct"]
    uniqueness = 100 - profile["duplicate_pct"]

    # Validity: percentage of non-zero numeric cells (assuming zeros might be invalid)
    validity = 100 - profile["zero_pct"] if profile["zero_cells"] > 0 else 100

    # Consistency: check for consistent dtypes
    quality_df = audit_quality(data)
    inconsistent_count = quality_df["inconsistent_dtype"].sum()
    consistency = 100 - (inconsistent_count / len(data.columns) * 100) if len(data.columns) > 0 else 100

    # Reliability: based on outlier percentage
    numeric_cols = data.select_dtypes(include=np.number).columns
    outlier_pct = 0
    if len(numeric_cols) > 0:
        total_outliers = 0
        total_numeric = 0
        for col in numeric_cols:
            q1 = data[col].quantile(0.25)
            q3 = data[col].quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                outliers = data[(data[col] < q1 - 1.5 * iqr) | (data[col] > q3 + 1.5 * iqr)]
                total_outliers += len(outliers)
                total_numeric += len(data[col].dropna())
        outlier_pct = (total_outliers / total_numeric * 100) if total_numeric > 0 else 0
    reliability = 100 - outlier_pct

    overall = np.mean([completeness, uniqueness, validity, consistency, reliability])

    return {
        "completeness": round(completeness, 2),
        "uniqueness": round(uniqueness, 2),
        "validity": round(validity, 2),
        "consistency": round(consistency, 2),
        "reliability": round(reliability, 2),
        "overall": round(overall, 2)
    }


def get_column_stats(data: pd.DataFrame) -> pd.DataFrame:
    """Get detailed statistics for each column."""
    stats_rows = []
    for col in data.columns:
        col_data = data[col]
        row = {
            "column": col,
            "dtype": str(col_data.dtype),
            "missing": int(col_data.isna().sum()),
            "missing_pct": round(col_data.isna().sum() / len(data) * 100, 2),
            "unique": int(col_data.nunique()),
        }

        if pd.api.types.is_numeric_dtype(col_data):
            row.update({
                "mean": round(col_data.mean(), 4),
                "std": round(col_data.std(), 4),
                "min": round(col_data.min(), 4),
                "max": round(col_data.max(), 4),
                "zeros": int((col_data == 0).sum()),
                "zeros_pct": round((col_data == 0).sum() / len(data) * 100, 2),
            })
            # Outliers
            q1 = col_data.quantile(0.25)
            q3 = col_data.quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                outliers = col_data[(col_data < q1 - 1.5 * iqr) | (col_data > q3 + 1.5 * iqr)]
                row["outliers"] = len(outliers)
                row["outliers_pct"] = round(len(outliers) / len(data) * 100, 2)
            else:
                row["outliers"] = 0
                row["outliers_pct"] = 0
        else:
            row.update({
                "mean": None, "std": None, "min": None, "max": None,
                "zeros": 0, "zeros_pct": 0, "outliers": 0, "outliers_pct": 0
            })

        stats_rows.append(row)

    return pd.DataFrame(stats_rows)


def detect_na_values(data: pd.DataFrame) -> pd.DataFrame:
    """Detect various NA representations."""
    na_patterns = ['na', 'n/a', 'na ', ' na', 'nan', 'none', 'null', '-', '?', 'missing', 'unknown', 'nil']
    results = []

    for col in data.columns:
        if data[col].dtype == 'object':
            for pattern in na_patterns:
                mask = data[col].astype(str).str.lower().str.strip() == pattern
                count = int(mask.sum())
                if count > 0:
                    results.append({
                        "column": col,
                        "pattern": pattern,
                        "count": count,
                        "percentage": round(count / len(data) * 100, 2)
                    })

    return pd.DataFrame(results)


def generate_report_data(
    original: pd.DataFrame,
    cleaned: pd.DataFrame,
    quality: pd.DataFrame,
    risks: pd.DataFrame,
    recommendations: pd.DataFrame,
    applied_actions: list,
    target_column: str = None
) -> dict[str, Any]:
    """Generate comprehensive report data."""
    original_profile = profile_dataset(original)
    cleaned_profile = profile_dataset(cleaned)
    original_scores = compute_quality_score(original)
    cleaned_scores = compute_quality_score(cleaned)
    comparison = compare_datasets(original, cleaned)
    model_eval = evaluate_model(cleaned, target_column)

    return {
        "dataset_info": {
            "original_name": getattr(original, "name", "dataset"),
            "cleaned_name": getattr(cleaned, "name", "dataset_cleaned"),
            "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
        },
        "original_stats": original_profile,
        "cleaned_stats": cleaned_profile,
        "comparison": comparison.to_dict("records"),
        "quality_audit": quality.to_dict("records"),
        "ml_risks": risks.to_dict("records"),
        "recommendations": recommendations.to_dict("records"),
        "applied_actions": applied_actions,
        "original_quality_scores": original_scores,
        "cleaned_quality_scores": cleaned_scores,
        "model_evaluation": model_eval,
        "improvement": {
            "completeness": cleaned_scores["completeness"] - original_scores["completeness"],
            "uniqueness": cleaned_scores["uniqueness"] - original_scores["uniqueness"],
            "validity": cleaned_scores["validity"] - original_scores["validity"],
            "consistency": cleaned_scores["consistency"] - original_scores["consistency"],
            "reliability": cleaned_scores["reliability"] - original_scores["reliability"],
            "overall": cleaned_scores["overall"] - original_scores["overall"],
        }
    }
