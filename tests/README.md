# Testing and Verification (tests/)

A comprehensive suite of test definitions, scripts, and bug trackers to maintain high quality.

## Directory Responsibilities
- Validate the logic of each sub-module independently (Unit Tests).
- Ensure components (Frontend UI -> Backend API -> Processing Engine) coordinate seamlessly (Integration Tests).
- Verify processing performance limits and execution times under large file streams (Performance Tests).
- Systematically log bugs, expected outcomes, and solutions.

## File Mapping
- `test_cases.md`: Written documentation of manual test cases and visual checks.
- `unit_test.py`: Pytest files checking parser, cleaner, metrics, and DB schemas.
- `integration_test.py`: API-level pipeline simulations testing raw uploads to database insertion.
- `performance_test.py`: Benchmark scripts checking dashboard load speeds and memory footprint.
- `bug_report.md`: Bug log capturing active failures, reproduction steps, and fixes.
