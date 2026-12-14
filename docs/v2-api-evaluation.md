# ORR API evaluation for version 2

Checked on 11 December 2026 against the live public API. No project ingestion code was implemented.

## Decision

Use the API as the main source for a railway-period performance pipeline. Fetch complete tables as JSON, archive each successful response, and perform numeric filtering and transformations locally or in the warehouse. Keep quarterly spreadsheets as reference material, not interchangeable API records.

The API supports the project narrative: operator trends, comparisons with Great Britain, and relationships between cancellations, punctuality and PPM. It also supplies useful engineering problems to solve: text types, missing-value markers, entity mapping, period calendars, revisions and response validation.

## Sources and method

- [API documentation](https://api.dataportal.orr.gov.uk/)
- [OpenAPI schema](https://api.dataportal.orr.gov.uk/swagger/v1/swagger.json)
- [Live metadata catalogue](https://api.dataportal.orr.gov.uk/api/metadata)
- [Official railway-period calendar](https://dataportal.orr.gov.uk/media/2250/railway-period-dates.ods)

Downloaded all records from the three relevant tables, inspected their fields and values, checked natural-key uniqueness and period coverage, compared GET with POST, tested equality and wildcard filters, checked one numeric filter, tested CSV output and representative error cases, and repeated a JSON request. These are point-in-time observations, not an availability or load test.

## Coverage check

| API table | Subject | Rows returned | Distinct periods | Earliest period | Latest period |
| --- | --- | ---: | ---: | --- | --- |
| 3124 | Cancellations by operator | 2,449 | 99 | 2019/20 P01 | 2026/27 P08 |
| 3138 | Punctuality by operator | 3,997 | 164 | 2014/15 P01 | 2026/27 P08 |
| 3114a | PPM by operator, sector and nation | 99 | 99 | 2019/20 P01 | 2026/27 P08 |

Latest period 2026/27 P08 runs from 18 October to 14 November 2026 according to the official calendar. These API tables therefore currently extend beyond the September 2026 endpoint of our quarterly downloads.

No financial-year/period combinations were missing between each table's first and last period. This does not mean every operator has complete usable history: operators have different coverage and some measures contain not-applicable values.

Tables 3124 and 3138 each contain 26 entities overall, including Great Britain, and 26 rows in the latest period. Lumo (East Coast) appears in 66 periods and Lumo (West Coast) in seven. Historical operator names and service coverage require source-note checks; the presence of a current operator label in an old period is not proof that the current organisation existed then.

## Structure and data-quality check

- All field values in these three JSON table responses were strings, including counts and percentages. Explicit numeric conversion is necessary.
- No duplicate `(time_period, national_or_operator)` keys in 3124 or `(time_period, operator)` keys in 3138. No duplicate periods in 3114a.
- Every cancellation operator-period key also existed in punctuality. This supports joining those tables after explicitly mapping their differently named entity fields.
- Row field sets were consistent within each downloaded table.
- Table 3114a is wide: entities are columns, rather than separate operator rows. It needs reshaping and an explicit mapping of operators versus national/geographic/sector aggregates.
- Found `[z]` cells: 319 in 3124, 6,545 in 3138, and 137 in 3114a. These must not become zero. Source notes are needed to interpret availability and other flags in future releases.
- After excluding `[z]`, all inspected numeric fields parsed successfully. No inspected percentage fields were outside 0–100.
- Published cancellation percentages were consistent with `100 * cancellation_number / number_of_trains_planned` to within 0.005 percentage points for usable records.
- The weighted cancellation count did not exactly equal `full + 0.5 * part` in 14 of 2,437 records with usable formula inputs. Maximum absolute difference was 0.7. The cause has not been established; preserve published values and investigate precision/methodology before enforcing exact equality.

Quarterly spreadsheets contain cover sheets and methodology notes that the JSON rows do not reproduce. Keep those references available.

## Endpoint and filtering check

| Check | Observed result | Implication |
| --- | --- | --- |
| GET full tables as JSON | HTTP 200; arrays of objects | Recommended initial ingestion interface |
| POST full cancellations query | 2,449 rows; same records as GET | Works, but uses a different response structure |
| POST operator and period equality filters | One Northern Trains row for 2026/27 P08, as expected | Useful for exploration |
| POST period `Like` filter | 207 rows for financial year starting April 2026 | Wildcard filtering worked in this test |
| Numeric `GreaterThan` filter | Incorrect as a numeric comparison; see below | Do numerical filtering after conversion |
| Repeated GET cancellations JSON | Identical response bytes | Repeatable during this short check; not proof of long-term stability |
| Column discovery endpoint | Returns field names, not rich descriptions | Useful for schema checks; insufficient as a data dictionary |

GET returns a JSON array of objects. POST returns an envelope with `columnNames` and positional `dataRows`, plus status information. A client must handle the chosen format explicitly.

### Numeric filter problem

Tested a POST query for table 3124 with:

```json
{
  "theme": "performance",
  "table": "3124",
  "parameters": [
    {
      "name": "periodic_cancellations_percentage",
      "value": "9",
      "operator": "GreaterThan"
    }
  ]
}
```

The server returned 36 records, including 12 `[z]` values. Local numeric conversion found 73 records above 9%. Server results exactly matched a text comparison in this test: values such as `10.61`, `13.93` and `37.50` were missed. Do not rely on this filter for numeric analysis.

## CSV and error-handling check

- GET table 3124 with `Accept: text/csv` returned HTTP 200 and CSV content type, but its body was an error sentence saying the response type could not be formatted as CSV. Repeated once with the same outcome. HTTP success alone is insufficient validation.
- POST CSV worked, but starts with a metadata line before the actual column header. After removing that line, the 2,449 records matched JSON. Prefer JSON to avoid this extra parsing requirement.
- An unknown table returned HTTP 404 with a structured error body.
- A nonexistent column in a POST filter returned HTTP 503, rather than a simple request-validation error. A retry policy must not retry every 503 indefinitely.
- A nonexistent operator returned HTTP 200 with zero rows. Successful HTTP status does not guarantee expected data coverage.

## Metadata, updates and operational limits

- No authentication was required for the tested endpoints.
- The metadata catalogue contained 31 tables. Quarterly tables 3123, 3133 and 3113 were not listed.
- All catalogue `row_count` and `last_updated` fields were null at the time of the check. Do not use these fields as reliable completeness checks or revision watermarks.
- Inspected documentation/schema did not expose pagination, an updated-since query, ETags or a numeric rate-limit allowance. This does not establish that the service has no limits. HTTP 429 is documented; avoid aggressive polling and handle throttling.
- Full JSON responses were approximately 1.56 MB, 2.63 MB and 0.12 MB for 3124, 3138 and 3114a respectively. Full snapshots are practical at this observed size.
- Normal tested requests completed in seconds, but this short evaluation does not establish an uptime guarantee or production service-level agreement. Authentication, behaviour and schemas may change.
- The available period label is not a start/end date. Use the official calendar: there are 13 periods per financial year, and periods 1 and 13 are exceptions to the usual 28-day duration.

## Implemented design

The project uses full JSON downloads, PostgreSQL publication in one transaction, and checksummed replay. See [the implementation decisions](../NOTES.md) and [the case study](findings.md).
