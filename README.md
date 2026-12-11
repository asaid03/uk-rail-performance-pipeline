# UK Rail Performance Pipeline — Version 2

A guided rebuild using the latest ORR rail performance release containing 2026 data.

## Current stage

Project skeleton only. No application code or dependencies yet.

Start with [the source investigation](docs/v2-source-investigation.md) before implementing ingestion.

## Structure

- `config/` — future configuration
- `data/raw/` — original source downloads
- `data/processed/` — future processed data
- `docs/` — investigation notes and design decisions
- `src/data_processing/` — future ingestion and validation
- `src/database/` — future database loading
- `src/api/` — future API
- `tests/` — future automated checks

## Data

Existing local data is retained for reference. Add the new download to `data/raw/v2/`.

Version 1 remains available on the `main` branch.
