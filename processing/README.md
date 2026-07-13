# Data Processing Engine (processing/)

Pure Python module implementing Pandas-based parsing, cleaning, and metric calculations. This is the pipeline engine.

## Directory Responsibilities
- Parse raw CSV, unstructured TXT, and structured LOG lines.
- Clean dirty fields, handle missing elements, and standardize schema types.
- Identify duplicate entries based on hashing or key comparisons.
- Classify rows with status tags (success/failed) using schema-conformity rules.
- Compute aggregate mathematical statistics and performance indicators.
- Produce standardized report structures for the exporter.

## File Mapping
- `parser.py`: Multi-format parser tokenizing file rows.
- `cleaner.py`: Standardizes fields and handles missing cells.
- `duplicate_detector.py`: Evaluates and removes duplicate entries.
- `status_classifier.py`: Evaluates rows for system classification.
- `metrics.py`: Aggregate data calculations.
- `report_generator.py`: Generates the underlying structure for printable reports.
