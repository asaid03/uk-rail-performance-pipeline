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

## Did Northern Trains improve in Period 08?

Northern's cancellation rate rose from **2.96% to 4.54%**, a deterioration of **1.58 percentage points**. The Great Britain rate rose by **0.98 percentage points**. Northern still had a lower rate, but its advantage narrowed from **0.65 to 0.05 percentage points**.

| Period 08 | Entity | Trains planned | Part cancellations | Full cancellations | ORR cancellation rate |
| --- | --- | ---: | ---: | ---: | ---: |
| 2025/26 | Northern Trains | 67,672 | 1,325 | 1,343 | 2.96% |
| 2025/26 | Great Britain | 591,601 | 13,733 | 14,503 | 3.61% |
| 2026/27 | Northern Trains | 69,909 | 1,997 | 2,175 | 4.54% |
| 2026/27 | Great Britain | 593,179 | 17,770 | 18,317 | 4.59% |

The comparison covers 12 October–8 November 2025 and 18 October–14 November 2026. Great Britain includes Northern. ORR counts a full cancellation as one and a part cancellation as half when calculating the rate. Figures use the published percentages from the 13 December 2026 snapshot. [ORR table 3124](https://api.dataportal.orr.gov.uk/api/tables/performance/3124) · [Railway period dates](https://dataportal.orr.gov.uk/media/2250/railway-period-dates.ods)

Run this query against the populated PostgreSQL `cancellations` table from [the v2 pipeline](https://github.com/asaid03/uk-rail-performance-pipeline/pull/1). The final column measures the year-on-year change in percentage points for each entity.

```sql
SELECT period_start_year, entity, trains_planned, part_cancelled, full_cancelled,
       cancellation_pct,
       cancellation_pct - LAG(cancellation_pct) OVER (
           PARTITION BY entity ORDER BY period_start_year
       ) AS change_pp
FROM cancellations
WHERE period_number = 8
  AND period_start_year IN (2025, 2026)
  AND entity IN ('Northern Trains', 'Great Britain')
ORDER BY period_start_year, entity DESC;
```
