# UK Rail Performance Pipeline — Version 2

A Python pipeline for [ORR cancellation data](https://api.dataportal.orr.gov.uk/api/tables/performance/3124). It archives the full JSON response in PostgreSQL, validates and publishes one row per railway period and entity, and serves the series through FastAPI.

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
