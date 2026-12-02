# Germany's business dynamism: starting less, or counting less?

Data story project for **Visual Communication and Data Storytelling (MDSSB-MET-03)**, Constructor University, Fall 2026.

**Team:** Pelin Kimiz, Mamata Thapa, Atul Garg, Daniel Karumanchi, Ahmet Efe Gelibolu

## What this project is about

Germany is the EU's biggest economy, but in 2024 only 7.8% of its active businesses were new, compared with 10.4% in the EU-27. We show that the gap appears in every sector and that fewer new German businesses survive their first year. Then we show that part of the gap comes from how businesses are counted: Germany's business register only includes businesses with at least 22,000 euros turnover a year or with employees. If we count only new firms with employees, Germany starts more than France, Spain or Italy.

## Data

- **Eurostat, Business demography by size class and NACE Rev. 2 activity** (`bd_size`), 2021-2024
  https://ec.europa.eu/eurostat/databrowser/view/bd_size/default/table?lang=en
- **Eurostat, Population change at national level** (`demo_gind`), for the per-resident numbers
  https://ec.europa.eu/eurostat/databrowser/view/demo_gind/default/table?lang=en
- **Eurostat, business demography metadata for Germany and France**, for the register rules
  https://ec.europa.eu/eurostat/cache/metadata/EN/bd_simsbd21_de.htm
- **KfW-Gründungsmonitor 2026**, number of people who started a business in Germany (typed in from the PDF, see `scripts/get_data.py`)
- **INSEE, Insee Première No. 2037**, business creations in France in 2024
- **Country shapes for the map:** `data/europe_50m.json` from the sane-topojson package by Plotly (MIT license), saved so the map works without internet

Main variables: birth rate, death rate, survival rate (1 to 3 years), number of active businesses, number of new businesses.
Breakdowns: country, year, sector (NACE), company size.

## Repository structure

```
scripts/           Python code (data download and charts)
data/              CSV files created by the scripts
figures/           interactive charts (HTML) created by the scripts
storyboard/        one markdown file per story point: message, chart, numbers, sources
index.qmd          the report
presentation.qmd   the slides
references.bib     sources
TASKS.md           who does what, and when
```

Story order and the script for each part:

| Part | Topic | Script |
|---|---|---|
| Insight 1 | Official numbers | `insight1_map.py`, `insight1_interactive.py` |
| Insight 2 | Sectors | `insight2_sectors.py` |
| Insight 3 | Survival | `insight3_survival.py` |
| Insight 4 | Side businesses (KfW) | `insight4_side_businesses.py` |
| Insight 5 | Who gets counted | `insight5_data.py`, `insight5_interactive.py` |
| Conclusion | Rank with and without one-person firms | `conclusion_rank.py` |

`helpers.py` holds the list of EU-27 countries used by several scripts.

## How to run

```
pip install pandas requests plotly
python scripts/get_data.py                 # downloads the Eurostat and KfW data into data/
python scripts/insight5_data.py            # downloads the extra data for insight 5
python scripts/insight1_map.py             # insight 1 map
python scripts/insight1_interactive.py     # insight 1 charts
python scripts/insight2_sectors.py         # insight 2 charts
python scripts/insight3_survival.py        # insight 3 charts
python scripts/insight4_side_businesses.py # insight 4 chart
python scripts/insight5_interactive.py     # insight 5 charts
python scripts/conclusion_rank.py          # conclusion chart
quarto preview
```

Run the commands from the main folder of the repository. Use `quarto preview` to see the report and the slides with the interactive charts.

## Note on the commit history

Two commits from 19 November 2026 (`ff01759` and its merge `a5e247e`) show "Rakesh Lad" as author. They contain Mamata Thapa's Insight 3 work, pushed from a borrowed laptop.
