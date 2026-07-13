# Reports (reports/)

Contains report generation templates and the temporary storage area for output files.

## Directory Responsibilities
- Define visual structures (templates) for PDF and spreadsheet reports.
- Act as the designated output directory for exported summaries.

## File Mapping
- `templates/pdf_template.html`: HTML/CSS print template compiled by Jinja2 to render PDF reports.
- `generated/`: Folder used to write export PDF/Excel binaries temporarily before downloading.
