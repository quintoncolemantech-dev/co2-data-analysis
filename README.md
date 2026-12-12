# Public data analysis: CO2 at Mauna Loa

Cleans NOAA's monthly CO2 record, computes annual averages with SQL, and cross-checks every year against pandas.

[![tests](https://github.com/quintoncolemantech-dev/co2-data-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/quintoncolemantech-dev/co2-data-analysis/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

![Demo](docs/demo.gif)

## Findings (full years only)
- 1959: 315.98 ppm. 2025: 427.35 ppm, an increase of 111.37 ppm.
- Average growth: 0.86 ppm/year in the 1960s, 1.57 in the 1990s, 2.39 in the 2010s.

![Annual mean CO2](docs/co2_annual.png)

## What the checks caught
- **Placeholders:** 585 values such as `-9.99` mean "not measured" and were turned into blanks, not averaged in.
- **Partial years:** 1958 and 2026 are incomplete and were dropped so they do not skew the averages.
- **Rounding:** the first cross-check failed. Four years differed by 0.01 ppm because SQLite and pandas round halves differently. The fix compares the values before rounding.

## Data
NOAA Global Monitoring Laboratory, Mauna Loa monthly mean CO2, via [datasets/co2-ppm](https://github.com/datasets/co2-ppm) (public domain).

## Run it
```bash
pip install -r requirements-dev.txt
python -m analysis.co2 --chart
pytest -v
```

## License
MIT
