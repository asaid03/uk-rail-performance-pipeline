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
