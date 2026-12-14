# Field guide

Use this when choosing measures and joining tables. All three source tables describe passenger services in Great Britain. The quarterly workbooks used different table numbers. The pipeline uses the periodic JSON tables.

| Question | API table | Quarterly reference | Unit and denominator |
| --- | --- | --- | --- |
| How much planned service was cancelled? | 3124 | 3123 | Full cancellations plus half of partial cancellations, as a percentage of planned trains |
| How punctual were station calls? | 3138 | 3133 | Percentage of recorded station stops meeting the 59-second, three-minute or 15-minute threshold |
| Did planned trains complete their calls and meet the destination threshold? | 3114a | 3113 | Percentage of planned trains meeting PPM |

## Joining safely

Use `(period_start_year, period_number, entity)` to join cancellations and punctuality. PPM also has `entity_level`. For an operator comparison, filter PPM to `operator` and bring in the national row separately as needed. Preserve operators missing an observation if the question concerns coverage. The matched-panel analysis deliberately includes only operators with both rates in both years.

The API time label combines a financial year and a railway period. For example, `Apr 2026 to Mar 2027 (Period 08)` becomes `(2026, 8)`. Each financial year contains 13 periods. Periods 1 and 13 have variable lengths. [ORR reporting calendar](https://dataportal.orr.gov.uk/media/2250/railway-period-dates.ods).

## Published columns

- **cancellations** — `trains_planned`, `part_cancelled`, `full_cancelled`, `cancellation_pct`. Counts and the published percentage are kept separately so service volume is visible.
- **punctuality** — `recorded_station_stops`, `on_time_pct`, `within_3_min_pct`, `within_15_min_pct`. The thresholds overlap. A stop within 59 seconds also counts toward the three- and 15-minute bands.
- **ppm** — `entity_level`, `ppm_pct`. The warehouse converts each wide period row into one observation per entity. Geographic and sector totals remain available alongside operators. The final-destination threshold varies by sector.
- **All three** — `snapshot_digest` identifies the exact archived response. Raw responses retain the other source fields, including moving annual indicators where supplied. `[z]` means not applicable and becomes SQL NULL.

The 14 December 2026 capture holds 99 periods of cancellations and PPM, and 164 periods of station-stop punctuality. Northern appears within the Great Britain total. Current source labels can cover predecessor services; a historical series needs interpretation when operators change. [ORR API catalogue](https://api.dataportal.orr.gov.uk/api/metadata) · [Methodology and revisions](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/).
