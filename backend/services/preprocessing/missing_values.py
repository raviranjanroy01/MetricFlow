"""Column-aware missing-value preprocessing operations."""

import pandas as pd


def handle_missing_values(
    dataframe: pd.DataFrame,
    *,
    columns: list[str] | None,
    numeric_strategy: str,
    categorical_strategy: str,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Fill or remove missing values and return a record of the changes."""
    processed_dataframe = dataframe.copy()
    selected_columns = columns or list(processed_dataframe.columns)
    unknown_columns = set(selected_columns) - set(processed_dataframe.columns)
    if unknown_columns:
        unknown_column_names = ", ".join(sorted(unknown_columns))
        raise ValueError(f"Unknown columns: {unknown_column_names}")

    missing_before = processed_dataframe[selected_columns].isna().sum().to_dict()
    for column in selected_columns:
        strategy = (
            numeric_strategy
            if pd.api.types.is_numeric_dtype(processed_dataframe[column])
            else categorical_strategy
        )
        processed_dataframe = _apply_strategy(processed_dataframe, column, strategy)

    missing_after = processed_dataframe[selected_columns].isna().sum().to_dict()
    return processed_dataframe, {
        "operation": "handle_missing_values",
        "columns": selected_columns,
        "numeric_strategy": numeric_strategy,
        "categorical_strategy": categorical_strategy,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "rows_before": len(dataframe),
        "rows_after": len(processed_dataframe),
    }


def _apply_strategy(
    dataframe: pd.DataFrame,
    column: str,
    strategy: str,
) -> pd.DataFrame:
    if strategy == "drop_rows":
        return dataframe.dropna(subset=[column]).copy()
    if strategy == "mean":
        return dataframe.assign(**{column: dataframe[column].fillna(dataframe[column].mean())})
    if strategy == "median":
        return dataframe.assign(**{column: dataframe[column].fillna(dataframe[column].median())})
    if strategy == "mode":
        mode = dataframe[column].mode(dropna=True)
        if not mode.empty:
            return dataframe.assign(**{column: dataframe[column].fillna(mode.iloc[0])})
        return dataframe
    if strategy == "unknown":
        return dataframe.assign(**{column: dataframe[column].fillna("Unknown")})
    if strategy == "forward_fill":
        return dataframe.assign(**{column: dataframe[column].ffill()})
    if strategy == "backward_fill":
        return dataframe.assign(**{column: dataframe[column].bfill()})
    raise ValueError(f"Unsupported missing-value strategy: {strategy}")
