# Changelog

## 0.1.0 - 2026-12-01

- Sum cargo CBM by container and compare it with planning capacities for 20GP (33.2), 40GP (67.7), 40HC (76.4) and 45HC (86.0) cubic metres.
- CBM may be taken from a column or computed from centimetre dimensions. `--usable` (default 0.85) warns of a tight fit. `--capacity` overrides the table. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
