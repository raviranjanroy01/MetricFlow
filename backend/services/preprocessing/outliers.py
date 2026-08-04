"""IQR outlier detection and optional treatment."""

import pandas as pd


def handle_outliers(
    dataframe: pd.DataFrame,
    *,
    columns: list[str] | None,
    action: str,
    multiplier: float,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Detect IQR outliers and keep, cap, or remove the affected rows."""
    processed_dataframe = dataframe.copy()
    selected_columns = columns or list(processed_dataframe.select_dtypes(include="number").columns)
    unknown_columns = set(selected_columns) - set(processed_dataframe.columns)
    if unknown_columns:
        raise ValueError(f"Unknown columns: {', '.join(sorted(unknown_columns))}")

    outlier_mask = pd.Series(False, index=processed_dataframe.index)
    bounds: dict[str, dict[str, float]] = {}
    for column in selected_columns:
        if not pd.api.types.is_numeric_dtype(processed_dataframe[column]):
            continue
        first_quartile = processed_dataframe[column].quantile(0.25)
        third_quartile = processed_dataframe[column].quantile(0.75)
        interquartile_range = third_quartile - first_quartile
        lower_bound = first_quartile - multiplier * interquartile_range
        upper_bound = third_quartile + multiplier * interquartile_range
        column_mask = (processed_dataframe[column] < lower_bound) | (processed_dataframe[column] > upper_bound)
        outlier_mask |= column_mask.fillna(False)
        bounds[column] = {"lower": float(lower_bound), "upper": float(upper_bound)}
        if action == "cap":
            processed_dataframe[column] = processed_dataframe[column].clip(lower_bound, upper_bound)

    if action == "remove":
        processed_dataframe = processed_dataframe.loc[~outlier_mask].copy()

    return processed_dataframe, {
        "operation": "handle_outliers",
        "method": "iqr",
        "action": action,
        "columns": selected_columns,
        "outliers_detected": int(outlier_mask.sum()),
        "rows_before": len(dataframe),
        "rows_after": len(processed_dataframe),
        "bounds": bounds,
    }
