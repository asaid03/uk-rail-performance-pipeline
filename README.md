# UK Rail Performance Pipeline — Version 2

A Python pipeline for ORR cancellations (3124) and station-stop punctuality (3138). Each refresh archives both JSON responses in PostgreSQL and publishes one row per railway period and entity in each table. FastAPI serves each operator's history at `/cancellations/{operator}` and `/punctuality/{operator}`.

## Did punctuality and cancellations tell the same story in Period 08?

Northern's performance deteriorated on both measures. The share of recorded station stops within three minutes of schedule fell **1.94 percentage points**, while its cancellation rate rose **1.58 points**. Great Britain also deteriorated on both measures. National punctuality fell more sharply, narrowing Northern's punctuality deficit from **8.35 to 6.44 points**. Northern's cancellation rate stayed slightly below the national rate.

| Entity | Within three minutes, 2025/26 → 2026/27 | Change | Cancellation rate, 2025/26 → 2026/27 | Change |
| --- | ---: | ---: | ---: | ---: |
| Northern Trains | 73.01% → 71.07% | −1.94 pp | 2.96% → 4.54% | +1.58 pp |
| Great Britain | 81.36% → 77.51% | −3.85 pp | 3.61% → 4.59% | +0.98 pp |

Period 08 covered 12 October–8 November 2025 and 18 October–14 November 2026. Punctuality counts recorded station stops; cancellations use planned trains. Great Britain includes Northern. The comparison uses the published period percentages in the 13 December 2026 snapshots. [ORR punctuality](https://api.dataportal.orr.gov.uk/api/tables/performance/3138) · [ORR cancellations](https://api.dataportal.orr.gov.uk/api/tables/performance/3124)

Reproduce the four rows and year-on-year changes with [the comparison query](sql/period_08_performance.sql). From PowerShell with Compose running:

```powershell
Get-Content -Raw sql/period_08_performance.sql | docker compose exec -T db psql -U rail -d rail -v ON_ERROR_STOP=1
```

## Run with Docker Compose

From PowerShell, create a local password for this database on first setup and start the services. Keep the same password when reusing the database volume. The generated `.env` is ignored by Git.

~~~powershell
if (!(Test-Path .env)) { Set-Content -Encoding ascii .env ("POSTGRES_PASSWORD=" + [guid]::NewGuid().ToString("N")) }
docker compose up --build -d
~~~

Open [API documentation](http://localhost:8000/docs) or [Northern Trains cancellations](http://localhost:8000/cancellations/Northern%20Trains). Startup waits for PostgreSQL and the initial API pull. Inspect ingestion with `docker compose logs ingest`. Refresh with `docker compose run --rm ingest`. Stop with `docker compose down`; the named volume retains the data.

## Run locally

Use Python 3.11 and PostgreSQL 15. Install `requirements.txt` and set `DATABASE_URL` or the standard PostgreSQL connection variables for a database where your user can create tables. Run `python -m src.database.load`, then `python -m uvicorn src.api.main:app`.

Run `python -m unittest discover -s tests -v`. To include database integration tests, point the connection at a test database and set `RAIL_TEST_POSTGRES=1`. CI enables these tests and starts the Compose stack with a small local fixture. See [implementation notes](NOTES.md) for assumptions and verification.

## Data

Quarterly reference spreadsheets can be kept in `data/raw/v2/`. The v2 loader pulls the four-week railway-period API data directly. Old source files and generated data have been removed.

Version 1 remains available on the `main` branch.
