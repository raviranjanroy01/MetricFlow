"""Duplicate-row preprocessing operations."""

import pandas as pd


def handle_duplicates(
    dataframe: pd.DataFrame,
    *,
    keep: str = "first",
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Remove duplicate rows without changing the caller's DataFrame."""
    if keep not in {"first", "last"}:
        raise ValueError("keep must be 'first' or 'last'")

    duplicate_count = int(dataframe.duplicated(keep=keep).sum())
    processed_dataframe = dataframe.drop_duplicates(keep=keep).copy()

    return processed_dataframe, {
        "operation": "remove_duplicates",
        "keep": keep,
        "rows_before": len(dataframe),
        "rows_removed": duplicate_count,
        "rows_after": len(processed_dataframe),
    }
