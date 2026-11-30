> **Need to check that the cargo CBM on a packing list still fits the dry container you booked, before the box is packed? Start here.**
> cube-csv sums cargo cubic metres by container, and compares the total with a published planning capacity for 20GP, 40GP, 40HC and 45HC. It is an arithmetic check, not a 3D stow plan.

<div align="center">

# cube-csv

**Does the cargo CBM on this list still fit the dry container you booked?**

[![CI](https://github.com/purkat0301-sys/cube-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/cube-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="cube-csv reporting a 20GP over planning capacity, a tight 40GP and an unknown box type" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A packing list can still add up to more cubic metres than the dry box you booked, or sit so close to the roof that nobody wanted to be the one to say it. cube-csv is a local check on that CSV.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/cube-csv

cube-csv load.csv
cube-csv load.csv --type 40HC --usable 0.85
cube-csv load.csv --capacity 76.4
```

Default columns (with aliases): optional `container` / `container_id`, `type` / `container_type` (or `--type`), and either `cbm` / `m3` or `length`, `width`, `height` in centimetres, with optional `pieces` (default 1). CBM from centimetres is `L x W x H x pieces / 1,000,000`.

Planning capacities (cubic metres), industry-typical figures used by many forwarders, not a measurement of any one box:

| Type | Also accepted | Planning CBM |
|---|---|---|
| 20GP | 20ST, 20DV, 20FT | 33.2 |
| 40GP | 40ST, 40DV, 40FT | 67.7 |
| 40HC | 40HQ | 76.4 |
| 45HC | 45HQ, 45FT | 86.0 |

Confirm the actual internal volume with the carrier or the equipment interchange receipt before booking. `--capacity` overrides the table for every container in the file.

## What it checks

| Code | Meaning |
|---|---|
| `over-capacity` | Cargo CBM is above the planning capacity |
| `tight-fit` | Warning: cargo CBM is above `--usable` of capacity (default 0.85) but still within the nominal figure |
| `unknown-type` | The type is not in the table above |
| `type-disagree` | Two rows for the same container id name different types |
| `missing-cbm`, `bad-cbm`, `bad-dimension`, `bad-number` | Volume or size is empty, not positive, or not a number |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/cube-csv
- run: cube-csv load.csv
```

## Limitations

- This is not a 3D stowage planner. Shape, stacking rules, weight limits and axle loads are not checked.
- Planning capacities vary by carrier, box and year. The defaults are typical, not a guarantee.
- Dimensions are treated as centimetres when CBM is computed from L x W x H.
- Tested on made-up files and a public carton-arithmetic check, not on a live booking extract.

## Compared with other options

A GitHub search on 2026-12-01 found container load *planners* and calculators. cube-csv is a zero-dependency Python CLI that audits a packing CSV against a planning capacity. Related: [dim-csv](https://github.com/purkat0301-sys/dim-csv), [pack-csv](https://github.com/purkat0301-sys/pack-csv), [vgm-check](https://github.com/purkat0301-sys/vgm-check).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
