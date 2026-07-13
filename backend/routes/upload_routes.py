# upload_routes.py
# Responsibility: Router handling file uploads.
# - Exposes POST endpoints for file uploads (CSV, TXT, LOG).
# - Performs basic format and size checks before writing to temporary storage.
# - Triggers validation and parsing pipeline services.
