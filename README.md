# Great Britain rail performance pipeline

This Python pipeline tracks cancellations, station punctuality and destination arrivals across **25 train operators** in Great Britain. Each refresh validates three Office of Rail and Road (ORR) datasets and publishes them together in PostgreSQL. FastAPI serves each operator’s history. A dated snapshot lets anyone reproduce the analysis after ORR revises its figures.

**Across operators, the decline was widespread.** Comparing the four-week autumn reporting period (Period 08) in 2025 and 2026, **18 of the 24 operators** with cancellation and punctuality rates available in both periods had more cancellations as a share of planned trains *and* a smaller share of recorded stops within three minutes of schedule. [See the matched-operator SQL](sql/operator_breadth.sql).

**Who moved most?** Heathrow Express, Merseyrail and South Western Railway were the only operators to improve on all three measures. Hull Trains cut its cancellation rate the most, yet its three-minute punctuality fell 8.69 percentage points. The table ranks year-on-year changes in the published rates. [Starting rates, service volumes and full ranking SQL](docs/findings.md#which-operators-moved-most).

| Measure | Largest improvement | Largest deterioration |
| --- | --- | --- |
| Cancellation rate | Hull Trains −1.06 pp | Lumo (East Coast) +6.08 pp |
| Three-minute punctuality | Heathrow Express +1.00 pp | Caledonian Sleeper −23.16 pp |
| Public Performance Measure (PPM) | Merseyrail +0.92 pp | Grand Central −23.58 pp |

**Northern Trains is the case study.** Its three-minute punctuality fell 1.94 percentage points, but its gap to Great Britain narrowed because the national figure fell 3.85 points. Great Britain includes Northern. PPM counts planned trains that made all booked stops and met the arrival-time threshold at their destination.

| Period 08, 2025/26 → 2026/27 | Northern Trains | Great Britain |
| --- | ---: | ---: |
| Weighted cancellation rate | 2.96% → 4.54% | 3.61% → 4.59% |
| Recorded stops within three minutes | 73.01% → 71.07% | 81.36% → 77.51% |
| Public Performance Measure | 77.65% → 72.90% | 82.89% → 78.11% |

Northern's estimated cancellation rate fell from 5.84% in 2024/25 to 3.53% in 2025/26, even though the later Period 08 comparison worsened. [Read the findings and limitations](docs/findings.md) · [Inspect the SQL behind the table](sql/three_measure_comparison.sql) · [Review the pipeline tests](tests/test_postgres.py).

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

Once the API starts, open the [operator list](http://localhost:8000/operators) and use a name in the [interactive API docs](http://localhost:8000/docs). For example, [Avanti West Coast punctuality](http://localhost:8000/punctuality/Avanti%20West%20Coast) returns its history, newest period first. A successful demo load publishes **2,449 cancellation, 3,997 punctuality and 3,069 PPM observations**.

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
