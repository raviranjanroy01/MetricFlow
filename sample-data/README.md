# Sample Datasets (sample-data/)

Representative, beginner-friendly raw files to test and validate system performance.

## Directory Responsibilities
- Hold valid and invalid test files of varying formats (CSV, TXT, LOG).
- Provide reference samples representing a production stream.

## File Mapping
- `sample.csv`: Semicolon/comma separated values testing file structures.
- `sample.txt`: Unstructured text file testing free-form token parsing.
- `sample.log`: Standard server log lines testing timestamp and diagnostic level extraction.
- `production_sample.csv`: Large, multi-column database file testing duplicate extraction and bulk loading.
