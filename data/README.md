# Data files

Most files are created by `python scripts/get_data.py`, the Insight 5 files by `python scripts/insight5_data.py` (run from the main folder). Do not edit them by hand: re-run the script instead.

| File | Used for | What is inside |
|---|---|---|
| `birth_death_by_country.csv` | Insight 1, Insight 4 | All countries, 2021-2024: birth rate, death rate, net growth, number of enterprises, births, deaths |
| `by_sector.csv` | Insight 2 | Germany + EU-27 by sector (NACE). Use `is_main_section == True` for the broad sectors |
| `survival.csv` | Insight 3 | % of new enterprises still active after 1-5 years, all countries |
| `kfw_founders.csv` | Insight 4 | KfW founder numbers 2024 and 2025 (typed in from the report) |
| `by_size_countries.csv` | Insight 5, conclusion | Germany, France, Spain, Italy and EU-27 by company size: 0, 1-4, 5-9, 10+ employees |
| `population.csv` | Insight 5 | Population on 1 January, Germany, France, Spain, Italy |
| `europe_50m.json` | Insight 1 map | Country shapes from the sane-topojson package by Plotly (MIT license), so the map works without internet |
| `germany_long_series.csv` | pitch only | Germany birth and death rate 2008-2024 (two Eurostat datasets, see `source`) |
| `by_size.csv` | not used in the final story | Germany + EU-27 by company size |

## Columns

- `geo`, `geo_label`: country code and name (`EU27_2020` = EU as a whole)
- `time`: year
- `indic_sbs` / `indic_sbs_label`: which indicator
  - `ENT_BRTHR_PC` birth rate: new enterprises / active enterprises (%)
  - `ENT_DTHR_PC` death rate: closed enterprises / active enterprises (%)
  - `GRW_ENT_PC` net business population growth (%)
  - `ENT_NR`, `ENT_BRTH_NR`, `ENT_DTH_NR` number of active enterprises, births, deaths
  - `ENT_SRVLR_BRTH_PC` survival rate (%)
- `nace_r2`: sector code, `sizeclas`: company size, `age`: years survived (Y1-Y5)
- `value`: the number
- `flag`: Eurostat note. `b` = break in series, `p` = provisional, `e` = estimated, `d` = definition differs. Mention flagged values in chart notes.

## Things to keep in mind

- A "death" only counts if the business does not come back within 2 years, so the latest year is provisional.
- Before 2021 and from 2021 the data comes from two different datasets. Do not draw one line across 2020-2021.
- Eurostat counts enterprises. KfW counts people who start a business. They are not the same thing.
