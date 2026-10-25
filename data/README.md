# Data files

All files are created by `python scripts/get_data.py` (run from the main folder). Do not edit them by hand: re-run the script instead.

| File | Insight | What is inside |
|---|---|---|
| `birth_death_by_country.csv` | 1 Birth rate gap | All countries, 2021-2024: birth rate, death rate, net growth, number of enterprises, births, deaths |
| `germany_long_series.csv` | 1 / background | Germany birth and death rate 2008-2024 (two Eurostat datasets, see `source`) |
| `kfw_founders.csv` | 2 Side businesses | KfW founder numbers 2024 and 2025 (typed in from the report) |
| `survival.csv` | 3 Survival | % of new enterprises still active after 1-5 years, all countries |
| `by_sector.csv` | 4 Sectors | Germany + EU-27 by sector (NACE). Use `is_main_section == True` for the broad sectors |
| `by_size.csv` | 5 Company size | Germany + EU-27 by size: 0, 1-4, 5-9, 10+ employees |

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
