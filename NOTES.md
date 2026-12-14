# Implementation notes

Started from the v2 branch. It contained a project skeleton and an empty local ingestion file. The source for this iteration is ORR cancellations table 3124.

## Tests

The first tests cover the raw JSON contract, missing keys, duplicate operator-period records and preservation of source markers. They run offline with Python's unittest. The HTTP reader uses the standard library to avoid an extra dependency.

## GitHub Actions

Every push and pull request runs the same test discovery command on Python 3.11. The workflow only needs read access. Hosted execution requires the branch to be published.

## PostgreSQL

The loader retrieves full JSON from table 3124. Each distinct byte sequence is archived once with its SHA-256, URL and first load time. A transaction replaces the published records so historical revisions and removed rows are reflected together. PostgreSQL serializes writers with a transaction advisory lock. With overlapping requests, the last successful writer publishes its response.

The key is financial-year start, railway period (1–13) and source entity. Great Britain remains available as the national benchmark. Numeric columns preserve decimal precision. The loader maps the observed marker `[z]` to NULL while retaining its original bytes. Invalid numbers, unsupported periods and out-of-range measures abort publication. Exact equality with a reconstructed weighted score was rejected because ORR publishes rounded components.

The API reads the published cancellation series. This branch covers table 3124; the punctuality and PPM tables remain future work. The earlier Snowflake proposal in the evaluation was superseded by the decision to use PostgreSQL. CI runs integration tests in disposable schemas on PostgreSQL 15. The CI-only trust setting is scoped to the ephemeral runner's loopback port.

## Docker and verification

Compose starts a password-protected PostgreSQL service with a persistent volume, a one-shot ORR loader, and FastAPI after the first successful load. The container build copies only the app and requirements. The Docker CI job uses a fixed offline input to verify the image, connection, load order and HTTP endpoint on a Linux runner.

On 13 December 2026 a live GET loaded 2,449 rows into a temporary PostgreSQL 15 database. All seven Python tests passed with database integration enabled. This Windows host lacked a Docker engine and WSL distribution, so local container startup could not be verified. Hosted CI results are pending publication of this local branch.

The local HTTP smoke test returned 200 and 99 records for Northern Trains from that live load. The workflow and both Compose YAML files parsed locally.

The first hosted PostgreSQL job passed. The initial Docker run built the images but its HTTP request encountered a connection reset during startup. The API now has an HTTP health check and CI waits for it before asserting the published fixture response.

## ORR punctuality

The normal refresh now fetches both tables before publishing them together. Failure in either publication rolls back both. Table 3138 uses an `operator` key and counts recorded station stops. PostgreSQL stores the period's stop count and the published 59-second, three-minute and 15-minute percentages; the archived JSON preserves other bands and moving annual measures. The `[z]` marker maps to NULL. Negative or fractional stop counts and percentages outside 0–100 fail validation.

For the Period 08 comparison we chose ORR's three-minute measure and joined the published percentages by financial year, period and entity. Great Britain serves as an inclusive benchmark. A fall in punctuality and a rise in cancellations both indicate deterioration. These two annual observations do not establish a causal link.

PPM (3114a) completes the three-source refresh. One source row contains one period and 31 entity columns. An explicit map preserves national, geographic, sector and operator identities and rejects newly introduced columns until classified. Its raw bytes and published percentages share the same transaction as cancellations and punctuality.
