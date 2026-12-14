# Great Britain rail performance pipeline

How much did Northern Trains' reliability change in a year, and did the same thing happen across Great Britain? This project uses three Office of Rail and Road (ORR) datasets to follow planned trains, recorded station stops and destination arrivals through a Python, PostgreSQL and FastAPI pipeline.

**In Period 08, Northern went from 77.65% to 72.90% of planned trains meeting the Public Performance Measure.** Its cancellation rate also rose. Yet its three-minute station punctuality moved *closer* to the national benchmark because Great Britain's result fell faster.

| Period 08, 2025/26 → 2026/27 | Northern Trains | Great Britain |
| --- | ---: | ---: |
| Weighted cancellation rate | 2.96% → 4.54% | 3.61% → 4.59% |
| Recorded stops within three minutes | 73.01% → 71.07% | 81.36% → 77.51% |
| Public Performance Measure | 77.65% → 72.90% | 82.89% → 78.11% |

The annual history gives a different perspective. Northern's estimated cancellation rate fell from 5.84% to 3.53% in the last complete financial year. [Read the findings, comparisons across operators and limitations](docs/findings.md).

![Northern and Great Britain annual cancellation rates and three-minute station punctuality, 2019/20 to 2025/26](docs/annual-performance.png)

## Run the published analysis

Clone the **v2** branch. From the repository root, use Docker with Compose v2. The first build needs internet access for the images and dependencies. The demo then loads the bundled, checksummed data without contacting ORR. A live refresh is available separately.

```sh
git clone --branch v2 https://github.com/asaid03/uk-rail-performance-pipeline.git
cd uk-rail-performance-pipeline
```

Set a local PostgreSQL password once. Keep it with the database volume. In PowerShell:

```powershell
if (!(Test-Path .env)) { Set-Content -Encoding ascii .env ("POSTGRES_PASSWORD=" + [guid]::NewGuid().ToString("N")) }
```

On macOS or Linux:

```sh
test -e .env || (umask 077 && printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env)
```

Start the demo in either shell:

```sh
docker compose -f compose.yaml -f compose.demo.yaml up --build -d
```

Open [interactive API docs](http://localhost:8000/docs) or [Northern's PPM series](http://localhost:8000/ppm/Northern%20Trains). Each endpoint returns the entity, observation count and railway periods ordered newest first. A successful demo load publishes **2,449 cancellation, 3,997 punctuality and 3,069 PPM observations**.

To reproduce the headline table from PowerShell:

```powershell
Get-Content -Raw sql/three_measure_comparison.sql | docker compose exec -T db psql -U rail -d rail -v ON_ERROR_STOP=1
```

On macOS or Linux:

```sh
docker compose exec -T db psql -U rail -d rail -v ON_ERROR_STOP=1 < sql/three_measure_comparison.sql
```

For the newest available data, run `docker compose run --rm ingest`. To return to the published analysis, run `docker compose run --rm ingest python -m src.database.load --snapshot-dir examples/2026-12-14`. Stop with `docker compose down`. The named volume preserves PostgreSQL data between runs.

## How the pipeline works

```mermaid
flowchart LR
    A["ORR API · 3124 / 3138 / 3114a"] --> C["Python: validate and normalise"]
    B["Dated JSON + SHA-256 manifest"] --> C
    C --> D["PostgreSQL transaction"]
    D --> E["Raw responses by content hash"]
    D --> F["Period and entity tables"]
    F --> G["FastAPI operator history"]
    F --> H["SQL case study"]
```

| Source | What one published row measures | History in the example |
| --- | --- | --- |
| 3124 · cancellations | Planned trains, full and part cancellations, published rate for an entity and period | 2019/20 P01–2026/27 P08 |
| 3138 · punctuality | Recorded station stops and three punctuality thresholds for an entity and period | 2014/15 P01–2026/27 P08 |
| 3114a · PPM | Percentage meeting the destination-arrival measure for an operator, nation, geography or sector and period | 2019/20 P01–2026/27 P08 |

A release can revise historical figures. Fetching these small tables in full lets the loader capture those revisions. Each metric row points to its raw source digest. PostgreSQL publishes the three tables in one transaction, so an invalid percentage in the final table also rolls back the first two. A session lock coordinates concurrent refreshes. [Implementation decisions and known limits](NOTES.md).

## Explore and verify

For a first SQL query, compare Northern's service volume with the published national benchmark in the two reporting periods:

```sql
SELECT period_start_year, entity, trains_planned, part_cancelled, full_cancelled, cancellation_pct
FROM cancellations
WHERE period_start_year IN (2025, 2026) AND period_number = 8
  AND entity IN ('Northern Trains', 'Great Britain')
ORDER BY period_start_year, entity;
```

- [Findings and analysis SQL](docs/findings.md) — Northern versus Great Britain, full-year trends and a matched panel of operators.
- [Field guide](docs/v2-source-investigation.md) — keys, reporting levels, units and missing values.
- [Runbook](docs/runbook.md) — local Python setup, test database, refresh failures and raw-data inspection.
- [Source evaluation](docs/v2-api-evaluation.md) — observed API filtering and CSV behaviour that informed the ingestion design.
- [GitHub Actions](https://github.com/asaid03/uk-rail-performance-pipeline/actions/workflows/test.yml?query=branch%3Av2) — PostgreSQL integration tests, analytical regression checks and a Docker HTTP smoke test.

Data comes from the Office of Rail and Road. [Snapshot dates, checksums and attribution](examples/README.md).
