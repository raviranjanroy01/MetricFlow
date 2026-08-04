"""Orchestration for deterministic preprocessing operations."""

import pandas as pd

from schemas import PreprocessingConfig
from services.preprocessing.duplicates import handle_duplicates
from services.preprocessing.missing_values import handle_missing_values
from services.preprocessing.outliers import handle_outliers


def run_preprocessing_pipeline(
    dataframe: pd.DataFrame,
    config: PreprocessingConfig,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Run enabled preprocessing operations and retain a complete audit trail."""
    processed_dataframe = dataframe.copy()
    audit_steps: list[dict[str, object]] = []

    if config.missing_values.enabled:
        processed_dataframe, audit_entry = handle_missing_values(
            processed_dataframe,
            columns=config.missing_values.columns,
            numeric_strategy=config.missing_values.numeric_strategy,
            categorical_strategy=config.missing_values.categorical_strategy,
        )
        audit_steps.append(audit_entry)

    if config.duplicates.enabled:
        processed_dataframe, audit_entry = handle_duplicates(
            processed_dataframe,
            keep=config.duplicates.keep,
        )
        audit_steps.append(audit_entry)

    if config.outliers.enabled:
        processed_dataframe, audit_entry = handle_outliers(
            processed_dataframe,
            columns=config.outliers.columns,
            action=config.outliers.action,
            multiplier=config.outliers.multiplier,
        )
        audit_steps.append(audit_entry)

    return processed_dataframe, {
        "rows_before": len(dataframe),
        "rows_after": len(processed_dataframe),
        "steps": audit_steps,
    }
