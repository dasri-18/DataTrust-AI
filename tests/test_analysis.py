import pandas as pd

from src.analysis import (
    audit_quality,
    build_recommendations,
    compare_datasets,
    evaluate_model,
    analyze_risks,
    profile_dataset,
    repair_dataset,
    to_excel_bytes,
)
from src.ui.components import _build_default_repair_candidate


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "age": [20, None, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120],
            "city": ["A", None, "B", "B", "C", "C", "D", "D", "E", "F", "G", "H"],
            "target": ["yes", "no", "yes", "no", "yes", "no", "yes", "no", "yes", "no", "yes", "no"],
        }
    )


def test_profile_and_quality_audit_find_missing_values() -> None:
    data = sample_data()
    assert profile_dataset(data)["missing_cells"] == 2
    assert audit_quality(data).set_index("column").loc["age", "missing"] == 1


def test_repairs_remove_missing_values_and_compare_changes() -> None:
    data = sample_data()
    repaired = repair_dataset(data, build_recommendations(audit_quality(data), data))
    comparison = compare_datasets(data, repaired).set_index("metric")
    assert int(repaired.isna().sum().sum()) == 0
    assert comparison.loc["Missing cells", "after"] == 0


def test_selected_repairs_clear_missing_and_duplicate_metrics() -> None:
    data = pd.concat([sample_data(), sample_data().iloc[[0]]], ignore_index=True)
    repaired, operations = repair_dataset(
        data,
        build_recommendations(audit_quality(data), data),
        {"Dataset": "remove_duplicates", "age": "fill_median", "city": "fill_mode"},
        return_operations=True,
    )
    comparison = compare_datasets(data, repaired).set_index("metric")

    assert repaired.isna().sum().sum() == 0
    assert repaired.duplicated().sum() == 0
    assert comparison.loc["Missing cells", "after"] == 0
    assert comparison.loc["Duplicate rows", "after"] == 0
    assert comparison.loc["Duplicate %", "after"] == 0
    assert any("Removed" in operation for operation in operations)


def test_explicit_empty_repair_selection_does_not_change_raw_data() -> None:
    data = pd.concat([sample_data(), sample_data().iloc[[0]]], ignore_index=True)
    repaired = repair_dataset(data, build_recommendations(audit_quality(data), data), {})

    pd.testing.assert_frame_equal(repaired, data)


def test_risk_analysis_handles_multiple_numeric_features() -> None:
    data = pd.DataFrame(
        {
            "feature_a": [1, 2, 3, 4, 5],
            "feature_b": [2, 4, 6, 8, 10],
            "label": ["a", "b", "a", "b", "a"],
        }
    )

    risks = analyze_risks(data)

    assert risks["category"].eq("Feature Redundancy").any()
    assert risks["category"].eq("Data Leakage").any()


def test_cleaned_dataset_can_be_exported_to_excel() -> None:
    content = to_excel_bytes(sample_data())

    assert content.startswith(b"PK")


def test_default_repair_preview_clears_missing_and_duplicates_without_mutating_raw() -> None:
    data = pd.concat([sample_data(), sample_data().iloc[[0]]], ignore_index=True)
    original = data.copy(deep=True)

    preview, operations = _build_default_repair_candidate(data)
    comparison = compare_datasets(data, preview).set_index("metric")

    assert comparison.loc["Missing %", "after"] == 0
    assert comparison.loc["Duplicate rows", "after"] == 0
    assert comparison.loc["Duplicate %", "after"] == 0
    assert operations
    pd.testing.assert_frame_equal(data, original)


def test_model_evaluation_returns_accuracy_for_binary_target() -> None:
    result = evaluate_model(sample_data().fillna({"age": 55, "city": "A"}), "target")
    assert result["status"] == "Evaluation complete"
    assert result["accuracy"] is not None


def test_model_evaluation_reports_rare_target_classes() -> None:
    data = sample_data().fillna({"age": 55, "city": "A"})
    data.loc[0, "target"] = "rare"
    result = evaluate_model(data, "target")
    assert result["accuracy"] is None
    assert "needs at least 2 rows" in result["status"]