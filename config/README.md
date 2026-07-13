# System Configurations (config/)

Central storage for flexible parameters, mapping definitions, and business rules.

## Directory Responsibilities
- Expose editable rules so system behavior can be updated without rewriting code.
- Store column naming schemas, accepted file formats, and threshold settings.

## File Mapping
- `app_config.json`: Server addresses, temporary folders, and environment parameters.
- `cleaning_rules.json`: Configurable definitions of parsing delimiters, column type expectations, and field validation criteria.
