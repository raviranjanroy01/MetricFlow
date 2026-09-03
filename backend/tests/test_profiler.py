from pathlib import Path

from services.preprocessing.profiler import calculate_file_metrics, generate_preprocessing_report


def test_edge_case_fixture_detects_quality_issues() -> None:
    content = (Path(__file__).resolve().parents[2] / "tests" / "metricflow_edge_cases.csv").read_bytes()

    total, valid, duplicates, quality = calculate_file_metrics(content, "csv")
    report = generate_preprocessing_report(content, "csv", {
        "total_records": total,
        "valid_records": valid,
        "duplicates_removed": duplicates,
        "quality_score": quality,
    })

    assert total == 20
    assert duplicates == 2
    assert valid < total
    assert quality < 100
    assert report["details"]["invalid_date_count"] == 6
    assert report["details"]["invalid_numeric_count"] == 2
    assert report["details"]["outlier_row_count"] > 0
