"""Storage, profiling, analysis, and serialization for CSV datasets."""

import json
from pathlib import Path
from uuid import uuid4

import pandas as pd
from fastapi import HTTPException

STORAGE_DIRECTORY = Path(__file__).resolve().parents[1] / "uploads"
PREVIEW_ROW_LIMIT = 25


def store_original_dataset(content: bytes, extension: str) -> str:
    STORAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    path = STORAGE_DIRECTORY / f"{uuid4().hex}.{extension}"
    path.write_bytes(content)
    return str(path)


def load_dataset(path: str) -> pd.DataFrame:
    dataset_path = Path(path)
    if not path or not dataset_path.is_file():
        raise HTTPException(status_code=409, detail="The original dataset is not available for processing.")
    try:
        return pd.read_csv(dataset_path)
    except (UnicodeDecodeError, pd.errors.ParserError) as error:
        raise HTTPException(status_code=400, detail="The CSV dataset could not be read.") from error


def save_processed_dataset(dataframe: pd.DataFrame) -> str:
    STORAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    path = STORAGE_DIRECTORY / f"{uuid4().hex}.processed.csv"
    dataframe.to_csv(path, index=False)
    return str(path)


def profile_dataset(dataframe: pd.DataFrame) -> dict[str, object]:
    column_profiles = []
    for column in dataframe.columns:
        series = dataframe[column]
        column_profiles.append({
            "name": str(column),
            "dtype": str(series.dtype),
            "missing": int(series.isna().sum()),
            "missing_percent": round(float(series.isna().mean() * 100), 2),
            "unique": int(series.nunique(dropna=True)),
        })

    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    categorical_columns = [column for column in dataframe.columns if column not in numeric_columns]
    return {
        "rows": int(len(dataframe)),
        "columns": int(len(dataframe.columns)),
        "duplicate_rows": int(dataframe.duplicated().sum()),
        "missing_values": {str(column): int(count) for column, count in dataframe.isna().sum().items()},
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "column_profiles": column_profiles,
    }


def preview_dataset(dataframe: pd.DataFrame) -> dict[str, object]:
    preview = dataframe.head(PREVIEW_ROW_LIMIT).where(pd.notna(dataframe), None)
    return {
        "columns": [str(column) for column in dataframe.columns],
        "rows": json.loads(preview.to_json(orient="records", date_format="iso")),
        "total_rows": int(len(dataframe)),
        "shown_rows": int(len(preview)),
    }


def analyze_dataset(dataframe: pd.DataFrame) -> dict[str, object]:
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    categorical_columns = [column for column in dataframe.columns if column not in numeric_columns]
    numerical_summary = {
        str(column): {
            "count": int(dataframe[column].count()),
            "mean": _number(dataframe[column].mean()),
            "median": _number(dataframe[column].median()),
            "min": _number(dataframe[column].min()),
            "max": _number(dataframe[column].max()),
        }
        for column in numeric_columns
    }
    categorical_summary = {
        str(column): {
            str(value): int(count)
            for value, count in dataframe[column].fillna("(missing)").value_counts().head(10).items()
        }
        for column in categorical_columns
    }
    correlations = dataframe[numeric_columns].corr().round(3).fillna(0).to_dict() if len(numeric_columns) > 1 else {}
    return {
        "numerical_summary": numerical_summary,
        "categorical_summary": categorical_summary,
        "correlations": correlations,
        "insights": _build_insights(dataframe),
    }


def _number(value: object) -> float | None:
    return None if pd.isna(value) else round(float(value), 4)


def _build_insights(dataframe: pd.DataFrame) -> list[str]:
    insights = []
    missing_count = int(dataframe.isna().sum().sum())
    if missing_count:
        insights.append(f"The dataset contains {missing_count} remaining missing values.")
    if dataframe.duplicated().any():
        insights.append(f"The dataset contains {int(dataframe.duplicated().sum())} duplicate rows.")
    if not insights:
        insights.append("No missing values or duplicate rows were detected after processing.")
    return insights
