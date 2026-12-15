# How did rail performance change across Great Britain?

## Was the deterioration widespread?

Of **24 operators** with comparable cancellation and punctuality rates in both periods, **18** had higher cancellation rates, **21** had lower three-minute punctuality and **18** worsened on both. Three improved on both. Each matched operator contributes one observation. An operator without a valid rate in either period is excluded; Great Britain serves separately as the volume-weighted national benchmark. [Matched-operator SQL](../sql/operator_breadth.sql)

## Which operators moved most?

Each comparison pairs an operator with its own Period 08 rate one year earlier. A falling cancellation rate is an improvement; higher three-minute punctuality and PPM are improvements. All three comparisons have 24 eligible operators. Lumo (West Coast) lacks a 2025 baseline. Great Britain, geographic totals and sector totals are excluded. Equal changes share a rank.

| Measure | Biggest improvement, 2025 → 2026 | Biggest deterioration, 2025 → 2026 |
| --- | --- | --- |
| Cancellation rate | Hull Trains: 2.25% → 1.19% (−1.06 pp) | Lumo (East Coast): 0.00% → 6.08% (+6.08 pp) |
| Recorded stops within three minutes | Heathrow Express: 87.00% → 88.00% (+1.00 pp) | Caledonian Sleeper: 65.89% → 42.73% (−23.16 pp) |
| PPM | Merseyrail: 91.08% → 92.00% (+0.92 pp) | Grand Central: 74.39% → 50.81% (−23.58 pp) |

Heathrow Express, Merseyrail and South Western Railway improved on all three measures. Hull Trains illustrates why separate rankings matter: it made the largest cancellation improvement, while three-minute punctuality fell from 64.82% to 56.13%.

Service volumes give those changes context. Lumo (East Coast) planned 251 and 296 trains in the two periods. Caledonian Sleeper had 1,196 and 1,142 recorded station stops. A given number of disrupted trains or stops moves a smaller operator’s rate further. These are four-week changes; comparing their effects on passengers would require passenger volumes.

Run the [full operator rankings](../sql/operator_period_rankings.sql) for both source percentages, the signed percentage-point change, the outcome and ranks in both directions for every eligible operator.

## Same period a year apart

In Period 08 of 2026/27, Northern recorded worse results than a year earlier on all three measures. The gap to the national benchmark moved differently for each metric. Northern lost most of its advantage on cancellations, closed some of its deficit in station-stop punctuality, and saw almost the same decline in destination performance as Great Britain.

Period 08 covered **12 October–8 November 2025** and **18 October–14 November 2026**. Each interval is 28 days. The table uses the published period values. Differences are percentage points.

| Measure | Northern 2025 | Northern 2026 | Change | GB 2025 | GB 2026 | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weighted cancellation rate ↓ | 2.96% | 4.54% | +1.58 | 3.61% | 4.59% | +0.98 |
| Recorded stops within three minutes ↑ | 73.01% | 71.07% | −1.94 | 81.36% | 77.51% | −3.85 |
| Public Performance Measure ↑ | 77.65% | 72.90% | −4.75 | 82.89% | 78.11% | −4.78 |

Arrows indicate the direction of better performance. Great Britain includes Northern. [Comparison SQL](../sql/three_measure_comparison.sql) · [Official railway-period dates](https://dataportal.orr.gov.uk/media/2250/railway-period-dates.ods)

**Cancellations.** Northern planned 69,909 trains in the later period, up from 67,672. Full cancellations rose from 1,343 to 2,175 and partial cancellations from 1,325 to 1,997. The rate accounts for service volume and weights a full cancellation as one and a partial as half. Northern's rate remained below Great Britain's by just 0.05 points, down from 0.65.

**Punctuality.** Northern's three-minute punctuality deficit narrowed from 8.35 to 6.44 points because the national result fell faster. The underlying recorded-stop counts were 736,437 and 699,202 for Northern. A train can contribute several stops, and missing stop observations affect coverage.

**Destination performance.** Northern's PPM deficit was 5.24 points in 2025 and 5.21 in 2026. PPM measures planned trains that make all booked calls and reach their destination within the applicable lateness threshold. The threshold is under ten minutes for long-distance operators and under five for the other sectors. These three measures count different events. Attributing the PPM change to cancellations versus late arrivals would require more detailed records. [ORR definitions, Appendix B](https://www.orr.gov.uk/sites/default/files/2023-08/28-pr23-first-supplementary-advice-uk-government.pdf)

## Does the annual history tell the same story?


![Two line charts comparing Northern and Great Britain across seven financial years. Northern's cancellation rate fell from 5.84% to 3.53% in the last complete year, while station-stop punctuality stayed near 79%.](annual-performance.png)

Northern's estimated cancellation rate fell from **5.84% in 2024/25 to 3.53% in 2025/26**, while planned trains rose from 836,085 to 886,129. Full cancellations fell from 39,219 to 22,342. Over those same years, Northern's estimated three-minute punctuality edged down from **78.66% to 78.50%**. Fewer cancellations over a full year can coincide with a slightly smaller share of stops meeting the punctuality threshold.

The chart requires all 13 periods and usable inputs for each year. Annual cancellation estimates use summed full and half-weighted partial cancellations divided by summed planned trains. Three-minute punctuality weights each published period percentage by recorded stops. ORR rounds source values, so both annual measures are estimates. Table 3114a supplies PPM percentages without their corresponding counts; the analysis uses period PPM directly. [Annual performance SQL](../sql/annual_performance.sql)

## Scope and provenance

The case study uses Great Britain mainline passenger rail. ORR's latest periods may be revised. The same railway period controls for reporting season only approximately. Operator labels follow ORR's published series; renames, service transfers and timetable changes affect historical comparisons. These aggregate figures establish changes in performance but cannot identify individual disrupted journeys or their causes.

All reported numbers use the archived 14 December 2026 release capture. The manifests identify the exact bytes. [Snapshot and attribution](../examples/README.md) · [Checksums](../examples/2026-12-14/manifest.json) · [ORR performance methodology and revisions](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/)
