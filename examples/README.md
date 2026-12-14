# Reproduce the December 2026 analysis

`2026-12-14/` contains the three complete ORR JSON responses retrieved on 14 December 2026, compressed with gzip. Each manifest entry includes the source URL, UTC retrieval time, row count and SHA-256 of the uncompressed bytes. The loader verifies the source and checksum before publication. The dated bundle is also used in the Docker CI test.

Source: Office of Rail and Road, Great Britain passenger rail performance management information. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [ORR terms](https://www.orr.gov.uk/terms-and-conditions) · [Data portal](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/)
