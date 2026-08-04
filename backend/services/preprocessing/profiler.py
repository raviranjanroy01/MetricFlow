"""Lightweight profiling for uploaded CSV and text datasets."""

import csv
import io
from collections.abc import Mapping

from fastapi import HTTPException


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
        valid_rows = [row for row in data_rows if any(cell.strip() for cell in row)]
        valid_records = len(valid_rows)
        normalized_records = [tuple(cell.strip() for cell in row) for row in valid_rows]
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
        blank_records = sum(not any(cell.strip() for cell in row) for row in data_rows)
        populated_cells = sum(bool(cell.strip()) for row in data_rows for cell in row)
        possible_cells = len(data_rows) * len(headers)
        details = {
            "format": "csv",
            "column_count": len(headers),
            "columns": headers,
            "blank_records": blank_records,
            "empty_cell_count": possible_cells - populated_cells,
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
