# Implementation notes

Started from the v2 branch. It contained a project skeleton and an empty local ingestion file. The source for this iteration is ORR cancellations table 3124.

## Tests

The first tests cover the raw JSON contract, missing keys, duplicate operator-period records and preservation of source markers. They run offline with Python's unittest. The HTTP reader uses the standard library to avoid an extra dependency.
