"""Insight 5: download the data for the Germany vs France, Spain, Italy comparison.

Saves two CSV files in data/:
- by_size_countries.csv  Eurostat bd_size: active enterprises, births and birth rate
                         by company size (0, 1-4, 5-9, 10+ employees, total),
                         Germany, France, Spain, Italy and EU-27, 2021-2024
- population.csv         Eurostat demo_gind: population on 1 January, same countries

Run from the main folder:  python scripts/insight5_data.py
Uses the download helpers from get_data.py (does not change that file).
"""

from get_data import DATA, NACE_TOTAL_NEW, get_eurostat, save

COUNTRIES = ["DE", "FR", "ES", "IT", "EU27_2020"]
COLS = ["geo", "sizeclas", "indic_sbs", "time", "value", "flag"]

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)

    print("Insight 5: business numbers by company size")
    df = get_eurostat("bd_size", geo=COUNTRIES, age="TOTAL", nace_r2=NACE_TOTAL_NEW,
                      sizeclas=["TOTAL", "0", "1-4", "5-9", "GE10"],
                      indic_sbs=["ENT_NR", "ENT_BRTH_NR", "ENT_BRTHR_PC"])
    save(df[COLS], "by_size_countries.csv")

    print("Insight 5: population")
    pop = get_eurostat("demo_gind", geo=COUNTRIES[:4], indic_de="JAN")
    pop = pop[pop["time"].between(2021, 2024)]
    save(pop[["geo", "indic_de", "time", "value", "flag"]], "population.csv")
