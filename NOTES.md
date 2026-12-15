# Findings and engineering notes

## What the data showed

Northern's Period 08 cancellation rate rose **1.58 percentage points** year on year. Its three-minute station punctuality fell **1.94 points**, and its Public Performance Measure fell **4.75 points**. Of 24 operators with complete paired cancellation and punctuality measures, 18 deteriorated on both. Across the last two complete financial years, Northern's estimated cancellation rate *improved* from 5.84% to 3.53%. Each comparison answers a different time-scale question. [Analysis, counts, chart and SQL](docs/findings.md).

## Source and storage choices

The v1 project read quarterly spreadsheets into SQLite. V2 fetches period-level JSON from three ORR endpoints. The live audit identified numerical filtering that behaved like text comparison and a CSV download that returned error text with HTTP 200. Full JSON downloads, explicit conversion and validation in Python give reproducible inputs. [Source audit](docs/v2-api-evaluation.md).

PostgreSQL runs locally, in Docker and in CI. Each raw table uniquely identifies an original response by SHA-256 and stores the bytes, source URL and first load timestamp. Each published row points back to its source digest. PostgreSQL NUMERIC preserves the source decimal precision. The three small tables fit in memory. A full transactional replacement keeps removed records and historical revisions consistent. The limited data volume does not warrant distributed processing or a paid warehouse.

The Python process takes a session advisory lock before acquisition. A concurrent CLI refresh exits, allowing the first to finish. The publication transaction uses the same lock key to serialize lower-level loaders. Raw archives and facts commit together. Identical bytes reuse their archive entry. A repeated release reproduces the same data, although publishing still rewrites the current fact rows.

## Data quality and modelling choices

- **Reporting time.** The key includes financial-year start and railway period 1–13. Period 08 compares the eighth railway period in each year. Boundary dates follow ORR's railway calendar.
- **Entities.** Great Britain is a benchmark that includes Northern. Operator rankings exclude it. The PPM source has 31 entity columns. An explicit mapping prevents an England and Wales or sector aggregate from entering an operator ranking. An unknown PPM column stops publication until classified.
- **Bad inputs.** Empty payloads, duplicate source keys, missing required fields, unparseable or nonfinite numbers, invalid periods and percentages outside 0–100 fail the load. Raw JSON retains `[z]`; typed measures use NULL. The supported missing-value vocabulary is deliberately small so new source markers receive review.
- **Coverage.** Live refreshes check for missing national benchmarks, gaps in the expected period sequence and previously published periods disappearing. Operators can enter and leave the service. The checks do not prove that every historical operator row is present. Replay permits earlier archived history deliberately.
- **Weighted figures.** An annual rate weights periods by the appropriate denominator. Small differences between the source weighted cancellation count and the reconstructed value make exact equality inappropriate. Annual estimates are labelled. PPM lacks count denominators in 3114a; the case study compares its published period percentages.
- **Source revisions.** The bundled capture freezes the evidence for this report. The three API downloads are separate requests. The database publishes them atomically, but ORR does not provide a shared release identifier across the three responses.

## Verification and scope

The offline example exercises the same publication code as the live API. CI covers HTTP failures, duplicate records, numeric validation, real PostgreSQL rollback and repeat loads, all three SQL findings, and API responses in a built container. The source capture and the tests have different jobs: the capture fixes the reported results, while synthetic fixtures deliberately trigger edge cases.

This release is designed for a local portfolio demonstration. A refresh is manual. An unattended deployment would need a persistent database, database backups, a scheduler, restricted service accounts and monitoring. The local Compose database is private to the container network and the HTTP port binds to loopback. The demo uses one database account; production access control is outside the scope of these results.

Quarterly statistics, train-level journeys and passenger counts have different reporting grains. A new question about individual routes or passenger impact would require another source. The case study describes association and leaves causes open.

## Repository cleanup

The README now reproduces the all-operator rankings first. The detailed Northern comparison and its annual chart live together in the findings. The three-measure SQL preserves the cancellation and punctuality columns used by the earlier two-measure query. That earlier query and the empty starter folders were retired. The original quarterly research questions remain as a record of the source choice. This pass changed documentation and repository layout only.
