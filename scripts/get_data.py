"""Download the Eurostat data for all insights and save it as CSV files in data/."""

from itertools import product
from pathlib import Path

import pandas as pd
import requests

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
DATA = Path("data")
NACE_TOTAL_NEW = "B-S_X_O_S94"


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


def by_sector():
    print("2. By sector")
    df = get_eurostat("bd_size", geo=["DE", "EU27_2020"], sizeclas="TOTAL", age="TOTAL",
                      indic_sbs=["ENT_BRTHR_PC", "ENT_DTHR_PC", "ENT_NR"])
    df["is_main_section"] = df["nace_r2"].str.fullmatch(r"[A-Z]")  # e.g. "C" = Manufacturing
    save(df, "by_sector.csv")


def survival():
    print("3. Survival rates")
    df = get_eurostat("bd_size", sizeclas="TOTAL", nace_r2=NACE_TOTAL_NEW,
                      age=["Y1", "Y2", "Y3", "Y4", "Y5"], indic_sbs="ENT_SRVLR_BRTH_PC")
    df["years_survived"] = df["age"].str[1:].astype(int)
    df["birth_year"] = df["time"] - df["years_survived"]
    save(df, "survival.csv")


def kfw_founders():
    # typed in from the KfW-Gruendungsmonitor 2026 PDF (page 1-2)
    print("4. KfW founders")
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
    for step in [birth_death_by_country, by_sector, survival, kfw_founders]:
        try:
            step()
        except Exception as e:
            print(f"  !! {step.__name__} failed: {e}")
            failed.append(step.__name__)
    print("\nDone." if not failed else f"\nDone, but these failed: {failed}")