"""Download the Eurostat data for all insights and save it as CSV files in data/."""

from itertools import product
from pathlib import Path

import pandas as pd
import requests

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
DATA = Path("data")
NACE_TOTAL_NEW = "B-S_X_O_S94"  # bd_size
NACE_TOTAL_OLD = "B-S_X_K642"   # bd_9bd_sz_cl_r2


def read_jsonstat(js):
    dim_ids = js["id"]
    codes, labels = [], []
    for d in dim_ids:
        cat = js["dimension"][d]["category"]
        codes.append(sorted(cat["index"], key=cat["index"].get))
        labels.append(cat.get("label", {}))

    values, status = js.get("value", {}), js.get("status", {})
    rows = []
    for pos, combo in enumerate(product(*codes)):
        key = str(pos)
        if values.get(key) is None:
            continue
        row = {}
        for d, c, lab in zip(dim_ids, combo, labels):
            row[d] = c
            if d not in ("freq", "time"):
                row[d + "_label"] = lab.get(c, c)
        row["value"] = values[key]
        row["flag"] = status.get(key, "")
        rows.append(row)
    df = pd.DataFrame(rows)
    if not df.empty:
        df["time"] = df["time"].astype(int)
    return df


def get_eurostat(dataset, **filters):
    # one request per combination of filter values
    keys = list(filters)
    lists = [v if isinstance(v, list) else [v] for v in filters.values()]
    parts = []
    for combo in product(*lists):
        params = {"format": "JSON", "lang": "EN", **dict(zip(keys, combo))}
        r = requests.get(API + dataset, params=params, timeout=180)
        r.raise_for_status()
        parts.append(read_jsonstat(r.json()))
    df = pd.concat(parts, ignore_index=True)
    if df.empty:
        raise ValueError(f"No data returned for {dataset} with {filters}")
    print(f"  {dataset}: {len(df):,} values")
    return df


def save(df, name):
    df.to_csv(DATA / name, index=False)
    print(f"  -> saved data/{name} ({len(df):,} rows)")


def birth_death_by_country():
    print("1. Birth/death rates by country")
    df = get_eurostat("bd_size", sizeclas="TOTAL", age="TOTAL", nace_r2=NACE_TOTAL_NEW,
                      indic_sbs=["ENT_BRTHR_PC", "ENT_DTHR_PC", "GRW_ENT_PC",
                                 "ENT_NR", "ENT_BRTH_NR", "ENT_DTH_NR"])
    save(df, "birth_death_by_country.csv")


def germany_long_series():
    print("2. Germany long series")
    old = get_eurostat("bd_9bd_sz_cl_r2", geo="DE", sizeclas="TOTAL",
                       nace_r2=NACE_TOTAL_OLD, indic_sb=["V97020", "V97030"])
    old["indicator"] = old["indic_sb"].map({"V97020": "Birth rate", "V97030": "Death rate"})
    old["source"] = "bd_9bd_sz_cl_r2"

    new = get_eurostat("bd_size", geo="DE", sizeclas="TOTAL", age="TOTAL",
                       nace_r2=NACE_TOTAL_NEW, indic_sbs=["ENT_BRTHR_PC", "ENT_DTHR_PC"])
    new["indicator"] = new["indic_sbs"].map({"ENT_BRTHR_PC": "Birth rate", "ENT_DTHR_PC": "Death rate"})
    new["source"] = "bd_size"

    cols = ["time", "indicator", "value", "flag", "source"]
    df = pd.concat([old[cols], new[cols]]).sort_values(["indicator", "time"])
    save(df, "germany_long_series.csv")


def by_sector():
    print("3. By sector")
    df = get_eurostat("bd_size", geo=["DE", "EU27_2020"], sizeclas="TOTAL", age="TOTAL",
                      indic_sbs=["ENT_BRTHR_PC", "ENT_DTHR_PC", "ENT_NR"])
    df["is_main_section"] = df["nace_r2"].str.fullmatch(r"[A-Z]")  # e.g. "C" = Manufacturing
    save(df, "by_sector.csv")


def by_size():
    print("4. By company size")
    df = get_eurostat("bd_size", geo=["DE", "EU27_2020"], age="TOTAL", nace_r2=NACE_TOTAL_NEW,
                      sizeclas=["TOTAL", "0", "1-4", "5-9", "GE10"],
                      indic_sbs=["ENT_BRTHR_PC", "ENT_DTHR_PC", "ENT_NR"])
    save(df, "by_size.csv")


def survival():
    print("5. Survival rates")
    df = get_eurostat("bd_size", sizeclas="TOTAL", nace_r2=NACE_TOTAL_NEW,
                      age=["Y1", "Y2", "Y3", "Y4", "Y5"], indic_sbs="ENT_SRVLR_BRTH_PC")
    df["years_survived"] = df["age"].str[1:].astype(int)
    df["birth_year"] = df["time"] - df["years_survived"]
    save(df, "survival.csv")


def kfw_founders():
    # typed in from the KfW-Gruendungsmonitor 2026 PDF (page 1-2)
    print("6. KfW founders")
    df = pd.DataFrame([
        {"year": 2024, "type": "All founders", "founders": 585000},
        {"year": 2024, "type": "Side business", "founders": 382000},
        {"year": 2025, "type": "All founders", "founders": 690000},
        {"year": 2025, "type": "Full-time", "founders": 206000},
        {"year": 2025, "type": "Side business", "founders": 483000},
    ])
    df["source"] = "KfW-Gruendungsmonitor 2026"
    save(df, "kfw_founders.csv")


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    failed = []
    for step in [birth_death_by_country, germany_long_series, by_sector,
                 by_size, survival, kfw_founders]:
        try:
            step()
        except Exception as e:
            print(f"  !! {step.__name__} failed: {e}")
            failed.append(step.__name__)
    print("\nDone." if not failed else f"\nDone, but these failed: {failed}")