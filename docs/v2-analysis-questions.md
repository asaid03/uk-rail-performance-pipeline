# Version 2: analysis questions

## Project purpose

Explain how train operators' punctuality and reliability change over time, how operators compare with each other, and how their results compare with Great Britain overall. Build a narrative supported by the data, with clear definitions and limitations.

These questions were drafted for the quarterly workbooks. The implemented case study uses the corresponding railway-period API tables. [Verified results](findings.md) · [Source mapping](v2-source-investigation.md).

## Available data

The downloaded workbooks state that they were published on 10 December 2026.

| Table | Coverage | Useful fields and structure |
| --- | --- | --- |
| 3123: cancellations | April 2019–September 2026 | Quarter, national/operator name, planned trains, part and full cancellations, weighted cancellations, responsibility categories, quarterly rate and moving annual rate |
| 3133: punctuality | April 2014–September 2026 | Quarter, national/operator name, recorded station stops, percentages within 59 seconds, 3 minutes and 15 minutes, plus moving annual measures |
| 3113: PPM | April 2019–September 2026 | Quarter with national, geographic, sector and operator percentages in separate columns; quarterly and moving annual tables appear vertically in the same sheet |

Source: [ORR passenger rail performance portal](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/). Definitions and fields above were checked against the cover and data sheets in `data/raw/v2/table-*.ods`.

## Distinguishing operators from totals

- An operator record describes one train company; it does not identify an individual train service or route.
- Great Britain is the national aggregate for the services covered by the measure. Use it as a benchmark and for national trends.
- Keep Great Britain out of operator rankings and operator sums: including it would double-count services.
- Table 3113 also contains geographic and sector aggregates. Distinguish these from operators when reshaping the data.
- Suggested modelling fields: `entity_name` and `entity_type`, with types such as `operator`, `national`, `geography` and `sector`. Confirm the complete classification during investigation.

## Questions to investigate

### Cancellations: first milestone

1. How has each operator's quarterly cancellation rate changed over time?
2. For July–September 2026, how does each operator compare with the same quarter in 2025?
3. Which operators have the highest and lowest cancellation rates in a selected quarter?
4. Which operators improved or worsened most relative to the same quarter a year earlier?
5. How does each operator compare with the Great Britain cancellation rate for the same quarter?
6. How many trains were part cancelled and fully cancelled in each complete year?
7. Do changes in cancellation counts reflect changing service volumes, changing cancellation rates, or both?
8. What does the moving annual cancellation rate show compared with the latest quarter?
9. Where responsibility data is available, how does the breakdown of cancellations change over time?

Use counts alongside rates. A larger operator may have more cancellations because it plans more trains. Differences in responsibility categories describe recorded attribution; they do not establish why a trend occurred.

### Punctuality

1. How have the percentages of recorded stops within 59 seconds, 3 minutes and 15 minutes changed for each operator?
2. Which operators improved or worsened most compared with the same quarter a year earlier?
3. How far above or below the national benchmark is each operator for each threshold?
4. Does an operator perform well at one threshold but poorly at another?
5. Does the moving annual measure suggest that a quarterly change is part of a longer trend?

These are measures of recorded station stops, not percentages of complete train journeys or individual passengers.

### PPM and relationships between measures

1. How has each operator's PPM changed over time?
2. Do PPM improvements coincide with lower cancellation rates, better station-stop punctuality, or both?
3. Are there quarters where PPM improves while another measure worsens?
4. How do comparisons change when acknowledging the different PPM arrival thresholds for operator types?

PPM measures the share of planned trains that complete their required calls and meet the applicable final-destination arrival threshold. It is not an average of the cancellation and punctuality percentages. Shared trends show association, not proof of causation. These aggregate tables cannot identify the outcome of each individual train.

### National narrative

1. Is Great Britain's performance improving or worsening compared with the same quarter a year earlier?
2. Are more operators improving, or is improvement concentrated in a few operators?
3. How has the gap between operators changed over time?
4. Does the conclusion depend on which performance measure we choose?

## Rules for fair comparisons

- Start with matching quarters across years to reduce seasonal differences.
- Distinguish calendar years from ORR financial years, which start in April.
- The files end in September 2026. Do not compare partial calendar-year 2026 totals with full calendar-year totals; compare matching year-to-date periods instead.
- Use percentage points for differences between rates: 6% falling to 4% is a reduction of 2 percentage points.
- Do not simply average quarterly percentages for annual rates. Use valid underlying numerators and denominators where available, or an appropriate published annual measure. Table 3113 percentages alone are insufficient to reconstruct exact annual PPM.
- Use the published Great Britain benchmark rather than averaging operator percentages.
- Align operator identity, dates and aggregation level before joining tables. Check renamings, service transfers and changes in coverage in the source notes.
- Preserve provisional and revision flags as metadata. Not applicable is not the same as zero.
- Separate quarterly figures from moving annual measures; do not combine them as extra observations.
- Check completeness before ranking, summing or comparing operators. Missing data must not look like good performance.
- Published figures may be rounded, so reconstructed calculations may differ slightly.

## Example narrative structure

Use actual calculated results to fill these placeholders later:

> In [quarter], [operator]'s cancellation rate was [rate]%, a change of [difference] percentage points from the same quarter a year earlier. It was [gap] percentage points above/below Great Britain. Planned service volume changed by [amount]. Punctuality and PPM [supported/showed a different pattern from] this result. [Relevant data limitation].

## First deliverable

Build one operator comparison for July–September 2026 versus July–September 2025 using Table 3123. Show planned trains, part cancellations, full cancellations, the published cancellation rate, its year-on-year change and the same-quarter national benchmark. Confirm both periods exist for the selected operator before calculating changes.

Choose the operator yourself and explain what you observe before expanding to rankings or the other datasets.
