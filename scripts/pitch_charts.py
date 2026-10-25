"""Make the two pitch charts in figures/ from the CSV files in data/."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

BLUE = "#2a78d6"
ORANGE = "#eb6834"
GREY_BAR = "#c3c2b7"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e1e0d9"

EU27 = {
    "BE": "Belgium", "BG": "Bulgaria", "CZ": "Czechia", "DK": "Denmark",
    "DE": "Germany", "EE": "Estonia", "IE": "Ireland", "EL": "Greece",
    "ES": "Spain", "FR": "France", "HR": "Croatia", "IT": "Italy",
    "CY": "Cyprus", "LV": "Latvia", "LT": "Lithuania", "LU": "Luxembourg",
    "HU": "Hungary", "MT": "Malta", "NL": "Netherlands", "AT": "Austria",
    "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SI": "Slovenia",
    "SK": "Slovakia", "FI": "Finland", "SE": "Sweden",
}


def load_data():
    countries = pd.read_csv(DATA_DIR / "birth_death_by_country.csv")
    births_2024 = countries[(countries["indic_sbs"] == "ENT_BRTHR_PC")
                            & (countries["time"] == 2024)].copy()
    germany = pd.read_csv(DATA_DIR / "germany_long_series.csv")
    births_2024["flag"] = births_2024["flag"].fillna("")
    germany["flag"] = germany["flag"].fillna("")
    return births_2024, germany


def style_axes(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GREY_BAR)
    ax.tick_params(colors=INK_2, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def ordinal(n):
    if n == 1:
        return ""
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}-"


def fig_birth_rate_by_country(births_2024):
    eu_avg = births_2024.loc[births_2024["geo"] == "EU27_2020", "value"].iloc[0]
    df = births_2024[births_2024["geo"].isin(EU27)].copy()
    df["country"] = df["geo"].map(EU27)
    df = df.sort_values("value").reset_index(drop=True)
    rank_de = df.index[df["geo"] == "DE"][0] + 1
    de_val = df.loc[df["geo"] == "DE", "value"].iloc[0]
    de_flag = df.loc[df["geo"] == "DE", "flag"].iloc[0]

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=200)
    ax.bar(df["country"], df["value"], width=0.75,
           color=[BLUE if g == "DE" else GREY_BAR for g in df["geo"]])
    ax.axhline(eu_avg, color=INK_2, linestyle="--", linewidth=1.2)
    ax.text(len(df) - 0.5, eu_avg + 0.3, f"EU-27 overall {eu_avg:.1f}%",
            ha="right", va="bottom", color=INK_2, fontsize=10.5)
    ax.annotate(f"Germany {de_val:.1f}%",
                xy=(rank_de - 1, de_val), xytext=(rank_de - 1, de_val + 1.1),
                ha="center", color=BLUE, fontsize=11.5, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=BLUE, lw=1),
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))

    style_axes(ax)
    ax.set_ylabel("New enterprises as % of active enterprises", color=INK_2)
    plt.xticks(rotation=60, ha="right", fontsize=10.5)
    ax.tick_params(axis="y", labelsize=10)
    ax.set_title(f"Germany has the {ordinal(rank_de)}lowest business birth rate in the EU",
                 loc="left", fontsize=14, fontweight="bold", color=INK, pad=22)
    ax.text(0, 1.02, "Enterprise birth rate, 2024, EU-27 countries",
            transform=ax.transAxes, color=INK_2, fontsize=10)
    note = " Germany value flagged as break in series." if "b" in de_flag else ""
    fig.text(0.01, 0.01, "Source: Eurostat, Business demography (bd_size). Industry, "
             "construction and market services." + note, fontsize=7.5, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_DIR / "fig1_birth_rate_2024.png", facecolor="white")
    plt.close(fig)


def fig_germany_over_time(germany):
    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=200)
    years = sorted(germany["time"].unique())
    ax.axvspan(2020.5, years[-1] + 0.5, color="#f1f0ec", zorder=0)  # new Eurostat method

    for label, color in [("Birth rate", BLUE), ("Death rate", ORANGE)]:
        d = germany[germany["indicator"] == label]
        for src in ["bd_9bd_sz_cl_r2", "bd_size"]:  # no line across 2020-2021
            part = d[d["source"] == src]
            brk = part["flag"].str.contains("b")
            ax.plot(part["time"], part["value"], color=color, linewidth=2.2, zorder=3)
            ax.scatter(part.loc[~brk, "time"], part.loc[~brk, "value"], color=color, s=28, zorder=4)
            ax.scatter(part.loc[brk, "time"], part.loc[brk, "value"], facecolor="white",
                       edgecolor=color, linewidth=1.8, s=42, zorder=5)
        last = d.iloc[-1]
        ax.text(last["time"] + 0.3, last["value"], f"{label}\n{last['value']:.1f}%",
                color=color, va="center", fontsize=11, fontweight="bold")

    ymax = germany["value"].max() + 0.8
    ax.set_ylim(germany["value"].min() - 0.8, ymax)
    ax.text(2008 - 0.3, ymax - 0.15, "Old Eurostat method (2008-2020)",
            color=INK_2, fontsize=10, va="top")
    ax.text(2020.7, ymax - 0.15, "New method (2021-2024)", color=INK_2, fontsize=10, va="top")

    style_axes(ax)
    ax.set_ylabel("% of active enterprises", color=INK_2, fontsize=11)
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45, fontsize=10)
    ax.tick_params(axis="y", labelsize=10)
    ax.set_xlim(years[0] - 0.5, years[-1] + 1.9)
    ax.set_title("Germany: in most years, more businesses closed than opened",
                 loc="left", fontsize=15, fontweight="bold", color=INK, pad=24)
    ax.text(0, 1.02, "Enterprise birth rate and death rate in Germany, % of active enterprises",
            transform=ax.transAxes, color=INK_2, fontsize=11)
    fig.text(0.01, 0.01,
             "Source: Eurostat bd_9bd_sz_cl_r2 (2008-2020) and bd_size (2021-2024). "
             "Hollow dot = Eurostat flags a break in series that year.\n"
             "2024 death rate is provisional. Do not compare across the 2020/2021 gap directly.",
             fontsize=8, color=INK_2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG_DIR / "fig2_germany_births_deaths.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    births_2024, germany = load_data()
    fig_birth_rate_by_country(births_2024)
    fig_germany_over_time(germany)
    print(germany.pivot_table(index="time", columns="indicator", values="value").round(2))