# status_classifier.py
# Responsibility: Quality classification logic.
# - Scans parsed records against structural validation rules.
# - Marks each record with a state tag: "SUCCESS" (clean, validated), "WARNING" (non-fatal inconsistencies), or "FAILED" (corrupted/missing critical data).
