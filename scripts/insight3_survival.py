"""Insight 3: survival of new businesses, Germany vs EU-27. Charts saved in figures/."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from pitch_charts import EU27, INK, INK_2, ordinal, style_axes

DATA_DIR = Path("data")
FIG_DIR = Path("figures")
DE_COLOR = "#D1495B"
EU_COLOR = "#1D86C9"
OTHER = "#D9D4CB"


def load():
    df = pd.read_csv(DATA_DIR / "survival.csv")
    df["flag"] = df["flag"].fillna("")
    return df


def fig_first_year_trend(df):
    y1 = df[(df["age"] == "Y1") & df["geo"].isin(["DE", "EU27_2020"])
            & df["birth_year"].between(2021, 2023)]

    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=200)
    for geo, name, color in [("EU27_2020", "EU-27", EU_COLOR), ("DE", "Germany", DE_COLOR)]:
        d = y1[y1["geo"] == geo].sort_values("birth_year")
        ax.plot(d["birth_year"], d["value"], color=color, linewidth=2.5, marker="o", markersize=7)
        for x, v in zip(d["birth_year"], d["value"]):
            ax.text(x, v + (0.45 if geo == "EU27_2020" else -0.45), f"{v:.1f}%", ha="center",
                    va="bottom" if geo == "EU27_2020" else "top", color=color, fontsize=10.5)
        ax.text(2023.12, d["value"].iloc[-1], name, color=color, va="center",
                fontsize=12, fontweight="bold")

    style_axes(ax)
    ax.set_xticks([2021, 2022, 2023])
    ax.set_xlim(2020.7, 2023.6)
    ax.set_ylim(75, 83)
    ax.set_xlabel("Year the businesses were founded", color=INK_2)
    ax.set_ylabel("% still active after 1 year", color=INK_2)
    ax.set_title("Fewer new German businesses survive their first year",
                 loc="left", fontsize=15, fontweight="bold", color=INK, pad=24)
    ax.text(0, 1.02, "Share of new enterprises still active one year after founding",
            transform=ax.transAxes, color=INK_2, fontsize=11)
    fig.text(0.01, 0.01, "Source: Eurostat, Business demography (bd_size), survival rate "
             "(ENT_SRVLR_BRTH_PC). Germany 2023 cohort (measured 2024) flagged as break in series.\n"
             "Y-axis starts at 75%.", fontsize=8, color=INK_2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG_DIR / "insight3_first_year_survival.png", facecolor="white")
    plt.close(fig)


def fig_ranking_2024(df):
    d = df[(df["age"] == "Y1") & (df["time"] == 2024)]
    eu_val = d.loc[d["geo"] == "EU27_2020", "value"].iloc[0]
    d = d[d["geo"].isin(EU27)].sort_values("value").reset_index(drop=True)
    d["country"] = d["geo"].map(EU27)
    rank_de = d.index[d["geo"] == "DE"][0] + 1
    de_val = d.loc[d["geo"] == "DE", "value"].iloc[0]

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=200)
    ax.bar(d["country"], d["value"], width=0.75,
           color=[DE_COLOR if g == "DE" else OTHER for g in d["geo"]])
    ax.axhline(eu_val, color=EU_COLOR, linestyle="--", linewidth=1.2)
    ax.text(-0.4, eu_val + 1.5, f"EU-27 overall {eu_val:.1f}%", color=EU_COLOR, fontsize=10.5,
            bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.annotate(f"Germany {de_val:.1f}%", xy=(rank_de - 1, de_val),
                xytext=(rank_de - 1, 92), ha="center", color=DE_COLOR, fontsize=11.5,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=DE_COLOR, lw=1),
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))

    style_axes(ax)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% still active after 1 year", color=INK_2)
    plt.xticks(rotation=60, ha="right", fontsize=10.5)
    ax.set_title(f"Germany has the {ordinal(rank_de)}lowest first-year survival rate in the EU",
                 loc="left", fontsize=14, fontweight="bold", color=INK, pad=22)
    ax.text(0, 1.02, "Share of enterprises founded in 2023 still active in 2024, EU-27 countries",
            transform=ax.transAxes, color=INK_2, fontsize=10)
    flagged = ", ".join(f"{EU27[g]} ({f})" for g, f in zip(d["geo"], d["flag"]) if f)
    fig.text(0.01, 0.01, "Source: Eurostat, Business demography (bd_size). "
             f"Flags: b = break in series, e = estimated: {flagged}.", fontsize=7.5, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_DIR / "insight3_survival_ranking_2024.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df = load()
    fig_first_year_trend(df)
    fig_ranking_2024(df)
    pick = df[df["geo"].isin(["DE", "EU27_2020"])]
    print(pick.pivot_table(index=["geo", "birth_year"], columns="age", values="value"))