# Running and checking the pipeline

## Docker

The [quickstart](../README.md#run-the-published-analysis) loads a fixed snapshot into a named PostgreSQL volume. Running `docker compose up --build -d` without the demo override uses the live ORR API. In either mode, the API starts after a successful database load. Use `docker compose ps -a` for service state and `docker compose logs ingest` for the loader result. The ingest container normally exits with code 0.

The HTTP API binds to `127.0.0.1:8000`. Example routes are `/cancellations/Northern%20Trains`, `/punctuality/Great%20Britain` and `/ppm/Northern%20Trains`. Each returns `operator`, `count` and a `data` array, newest first. PPM also accepts the mapped geography and sector labels. Unknown entities return 404. Explore the response in [Swagger UI](http://localhost:8000/docs).

Use `GET /operators` to find available operator labels. The national benchmark can be queried with the label `Great Britain`.

## Without Docker

Use Python 3.11, PostgreSQL 15 and an empty project database. The database user needs permission to create tables in the target schema. Set standard libpq environment variables (`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` and `PGPASSWORD`), use a local password file, or set `DATABASE_URL`. Keep credentials outside Git. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.database.load --snapshot-dir examples/2026-12-14
python -m uvicorn src.api.main:app
```

On macOS/Linux activate with `source .venv/bin/activate`. Run `python -m src.database.load` for a live refresh. For a database-only check, run `psql -v ON_ERROR_STOP=1 -f sql/three_measure_comparison.sql` using your libpq settings.

## Tests

From the repository root, install the requirements and run `python -m unittest discover -s tests -v`. Database tests skip unless explicitly enabled. For all tests, point libpq at a dedicated test database with schema-creation permission and set `RAIL_TEST_POSTGRES=1`. In PowerShell:

```powershell
$env:RAIL_TEST_POSTGRES = "1"
python -m unittest discover -s tests -v
```

Each database test creates and drops a uniquely named schema. The analytical regression test replays the bundled responses and executes the same SQL files linked in the findings. CI also builds the Docker image, loads controlled fixture data, waits for HTTP readiness and exercises the endpoints, including PPM after a complete replay.

## Inspect a published source

Run these statements with `psql`. The first query shows source lineage for the two cancellation observations; the second counts the unique archived responses. `first_loaded_at` is the time this database first saw these bytes. The capture manifest separately records when the portfolio copy was retrieved.

```sql
SELECT c.period_start_year, c.period_number, c.entity, c.cancellation_pct,
       s.digest, s.first_loaded_at, s.source_url, octet_length(s.response_body) AS bytes
FROM cancellations c
JOIN cancellation_snapshots s ON s.digest = c.snapshot_digest
WHERE c.entity = 'Northern Trains' AND c.period_number = 8
  AND c.period_start_year IN (2025, 2026)
ORDER BY c.period_start_year;

SELECT count(*) AS distinct_responses FROM cancellation_snapshots;
```

## When a refresh fails

| Symptom | What to check |
| --- | --- |
| ORR timeout, 429 or service error | The reader makes at most three attempts for eligible errors. Retry the refresh later. Run the pinned demo while ORR is unavailable. |
| Different PPM columns or unknown numeric marker | Check the raw source, its definitions and the PPM mapping. The transaction preserves the previous publication. Update a fixture before accepting a new source format. |
| Previous periods would disappear | Compare the ORR release and its coverage with the archived response. An explicit snapshot replay can restore a known release. |
| Another refresh is active | Wait for the active loader. The database releases the session lock when that connection closes. |
| Password authentication fails after restarting Compose | The existing database volume retains its original password. Use the matching local credential. |
| Unknown entity | Check the source label, including spaces and parentheses. Try `Great Britain` for the national benchmark. |

The volume contains published tables and archives. `docker compose down` keeps it. Back up the database before deliberately removing a volume.
