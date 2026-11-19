# Germany's business dynamism: fewer start-ups, more closures?

Data story project for **Visual Communication and Data Storytelling (MDSSB-MET-03)**, Constructor University, Fall 2026.

**Team:** Pelin Kimiz, Mamata Thapa, Atul Garg, Daniel Karumanchi, Ahmet Efe Gelibolu

## What this project is about

Germany is the EU's biggest economy, but in 2024 only 7.8% of its active enterprises were newly born, compared with 10.4% for the EU-27 overall. We look at how many businesses open and close in Germany, what kind of businesses people start, how long new businesses survive, and which sectors and company sizes drive this.

## Data

- **Eurostat, Business demography by size class and NACE Rev. 2 activity** (`bd_size`), 2021-2024
  https://ec.europa.eu/eurostat/databrowser/view/bd_size/default/table?lang=en
- **Eurostat, Business demography 2004-2020** (`bd_9bd_sz_cl_r2`), older version of the same data
  https://ec.europa.eu/eurostat/databrowser/view/bd_9bd_sz_cl_r2/default/table?lang=en
- Context: KfW-Gründungsmonitor 2026, Deutsche Bundesbank Monthly Report (March 2024), OECD Economic Survey of Germany (2025)

Main variables: birth rate, death rate, survival rate (1-5 years), number of active enterprises.
Breakdowns: country, year, sector (NACE), company size.

## Repository structure

```
scripts/     Python code (data download and charts)
data/        CSV files created by the scripts
figures/     charts created by the scripts
index.qmd    the report (news article form)
presentation.qmd   the slide deck (narrative form)
TASKS.md     who does what, and when
```

## How to run

```
pip install pandas matplotlib requests plotly
python scripts/get_data.py             # downloads all data into data/
python scripts/pitch_charts.py         # insight 1 chart
python scripts/insight2_chart.py       # insight 2 chart
python scripts/insight3_survival.py    # insight 3 static charts
python scripts/insight3_interactive.py # insight 3 interactive charts
python scripts/insight4_sectors.py     # insight 4 static charts
python scripts/insight4_interactive.py # insight 4 animated charts
quarto preview
```

Run the commands from the main folder of the repository. Use `quarto preview` to see the interactive charts. Opening `_site/index.html` directly may not show them.
