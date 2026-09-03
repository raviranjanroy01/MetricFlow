"""Lightweight profiling for uploaded CSV and text datasets."""

import csv
import io
import math
from collections.abc import Mapping
from datetime import datetime

from fastapi import HTTPException


DATE_COLUMN_TOKENS = ("date", "datetime", "timestamp")
NUMERIC_COLUMN_TOKENS = ("age", "amount", "count", "number", "price", "rate", "score", "spend", "total")


def _is_date_column(header: str) -> bool:
    return any(token in header.casefold() for token in DATE_COLUMN_TOKENS)


def _is_numeric_column(header: str) -> bool:
    return any(token in header.casefold() for token in NUMERIC_COLUMN_TOKENS)


def _is_valid_date(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _numeric_value(value: str) -> float | None:
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except ValueError:
        return None


def _csv_quality_details(headers: list[str], data_rows: list[list[str]]) -> tuple[int, int, int, int, int]:
    """Return blank rows, malformed dates, invalid numbers, duplicate rows, and outliers."""
    normalized_rows = [tuple(cell.strip() for cell in row) for row in data_rows if any(cell.strip() for cell in row)]
    duplicate_rows = len(normalized_rows) - len(set(normalized_rows))
    date_indexes = [index for index, header in enumerate(headers) if _is_date_column(header)]
    numeric_indexes = [index for index, header in enumerate(headers) if _is_numeric_column(header)]
    invalid_dates = sum(
        1
        for row in data_rows
        for index in date_indexes
        if index < len(row) and row[index].strip() and not _is_valid_date(row[index].strip())
    )
    invalid_numbers = sum(
        1
        for row in data_rows
        for index in numeric_indexes
        if index < len(row) and row[index].strip() and _numeric_value(row[index].strip()) is None
    )

    outlier_rows: set[int] = set()
    for index in numeric_indexes:
        values = [(row_index, _numeric_value(row[index].strip())) for row_index, row in enumerate(data_rows) if index < len(row) and row[index].strip()]
        numeric_values = sorted(value for _, value in values if value is not None)
        if len(numeric_values) < 4:
            continue
        lower_quartile = numeric_values[round((len(numeric_values) - 1) * 0.25)]
        upper_quartile = numeric_values[round((len(numeric_values) - 1) * 0.75)]
        spread = upper_quartile - lower_quartile
        lower_bound, upper_bound = lower_quartile - 1.5 * spread, upper_quartile + 1.5 * spread
        outlier_rows.update(row_index for row_index, value in values if value is not None and (value < lower_bound or value > upper_bound))

    blank_records = sum(not any(cell.strip() for cell in row) for row in data_rows)
    return blank_records, invalid_dates, invalid_numbers, duplicate_rows, len(outlier_rows)


def calculate_file_metrics(content: bytes, extension: str) -> tuple[int, int, int, float]:
    try:
        text_content = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="File must use UTF-8 text encoding.",
        ) from error

    if extension == "csv":
        try:
            rows = list(csv.reader(io.StringIO(text_content), strict=True))
        except csv.Error as error:
            raise HTTPException(
                status_code=400,
                detail="The CSV file is malformed. Please check its quotes and columns.",
            ) from error

        data_rows = rows[1:] if rows else []
        total_records = len(data_rows)
        headers = rows[0] if rows else []
        blank_records, invalid_dates, invalid_numbers, duplicates_removed, _ = _csv_quality_details(headers, data_rows)
        incomplete_records = sum(any(not cell.strip() for cell in row) for row in data_rows)
        valid_records = max(total_records - blank_records - incomplete_records - invalid_dates - invalid_numbers - duplicates_removed, 0)
    else:
        lines = text_content.splitlines()
        total_records = len(lines)
        valid_lines = [line for line in lines if line.strip()]
        valid_records = len(valid_lines)
        normalized_records = [line.strip() for line in valid_lines]

        duplicates_removed = len(normalized_records) - len(set(normalized_records))
    quality_score = 0.0
    if total_records > 0:
        quality_score = round((valid_records - duplicates_removed) / total_records * 100, 2)

    return total_records, valid_records, duplicates_removed, quality_score


def generate_preprocessing_report(
    content: bytes,
    extension: str,
    basic_metrics: Mapping[str, int | float],
) -> dict[str, object]:
    """Build additional non-destructive profile details for an uploaded dataset."""
    text_content = content.decode("utf-8-sig")

    if extension == "csv":
        rows = list(csv.reader(io.StringIO(text_content), strict=True))
        headers = rows[0] if rows else []
        data_rows = rows[1:] if rows else []
        blank_records, invalid_dates, invalid_numbers, duplicate_rows, outlier_rows = _csv_quality_details(headers, data_rows)
        populated_cells = sum(bool(cell.strip()) for row in data_rows for cell in row)
        possible_cells = len(data_rows) * len(headers)
        details = {
            "format": "csv",
            "column_count": len(headers),
            "columns": headers,
            "blank_records": blank_records,
            "empty_cell_count": possible_cells - populated_cells,
            "invalid_date_count": invalid_dates,
            "invalid_numeric_count": invalid_numbers,
            "duplicate_row_count": duplicate_rows,
            "outlier_row_count": outlier_rows,
        }
    else:
        lines = text_content.splitlines()
        non_empty_lines = [line for line in lines if line.strip()]
        details = {
            "format": extension,
            "line_count": len(lines),
            "blank_records": len(lines) - len(non_empty_lines),
            "longest_line_length": max((len(line) for line in lines), default=0),
        }

    return {**basic_metrics, "details": details}
