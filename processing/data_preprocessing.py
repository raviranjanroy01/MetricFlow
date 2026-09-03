"""Detailed, in-memory preprocessing for uploaded text data files."""

import csv
import io
from collections.abc import Mapping


def generate_preprocessing_report(
    content: bytes,
    extension: str,
    basic_metrics: Mapping[str, int | float],
) -> dict[str, object]:
    """Return additional metrics after the API's basic file validation.

    Uploaded content is passed directly from FastAPI and is never written to disk.
    """
    text_content = content.decode("utf-8-sig")

    if extension == "csv":
        rows = list(csv.reader(io.StringIO(text_content), strict=True))
        headers = rows[0] if rows else []
        data_rows = rows[1:] if rows else []
        blank_records = sum(not any(cell.strip() for cell in row) for row in data_rows)
        populated_cells = sum(
            bool(cell.strip()) for row in data_rows for cell in row
        )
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

    return {
        **basic_metrics,
        "details": details,
    }
