"""Insight 4: sectors. Germany vs EU-27 by broad sector (NACE). Charts saved in figures/."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from pitch_charts import BLUE, GREY_BAR, INK, INK_2, ORANGE, style_axes

DATA_DIR = Path("data")
FIG_DIR = Path("figures")
YEAR = 2024

# Short names so the labels fit on the chart
SHORT = {
    "B": "Mining",
    "C": "Manufacturing",
    "D": "Energy supply",
    "E": "Water & waste",
    "F": "Construction",
    "G": "Wholesale & retail trade",
    "H": "Transport & storage",
    "I": "Hotels & restaurants",
    "J": "Information & communication",
    "K": "Finance & insurance",
    "L": "Real estate",
    "M": "Professional & scientific services",
    "N": "Administrative & support services",
    "P": "Education",
    "Q": "Health & social work",
    "R": "Arts & entertainment",
}


def load():
    df = pd.read_csv(DATA_DIR / "by_sector.csv")
    df = df[(df["is_main_section"] == True) & (df["time"] == YEAR)].copy()  # noqa: E712
    df["flag"] = df["flag"].fillna("")
    df["sector"] = df["nace_r2"].map(SHORT)
    return df


def tidy_y_axis(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GREY_BAR)
    ax.tick_params(colors=INK_2, length=0)
    ax.grid(axis="x", color="#e1e0d9", linewidth=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)


def fig_birth_rate_by_sector(df):
    """Main chart: birth rate per sector, Germany vs EU-27."""
    b = df[df["indic_sbs"] == "ENT_BRTHR_PC"].pivot_table(
        index="sector", columns="geo", values="value")
    b = b.sort_values("DE", ascending=False)  # lowest German rate at the bottom
    y = range(len(b))

    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=200)
    ax.hlines(y, b["DE"], b["EU27_2020"], color=GREY_BAR, linewidth=2.5, zorder=1)
    ax.scatter(b["EU27_2020"], y, color=INK_2, s=55, zorder=3, label="EU-27")
    ax.scatter(b["DE"], y, color=BLUE, s=70, zorder=4, label="Germany")
    for i, (de, eu) in enumerate(zip(b["DE"], b["EU27_2020"])):
        ax.text(de - 0.35, i, f"{de:.1f}", color=BLUE, ha="right", va="center", fontsize=9)
        ax.text(eu + 0.35, i, f"{eu:.1f}", color=INK_2, ha="left", va="center", fontsize=9)

    tidy_y_axis(ax)
    ax.set_yticks(list(y))
    ax.set_yticklabels(b.index, fontsize=10.5, color=INK)
    ax.set_xlim(0, 18)
    ax.set_xlabel("New enterprises as % of active enterprises", color=INK_2)
    ax.legend(loc="lower right", frameon=False, fontsize=10.5)
    ax.set_title("Germany has fewer new businesses than the EU in every sector",
                 loc="left", fontsize=14, fontweight="bold", color=INK, pad=22, x=-0.3)
    ax.text(-0.3, 1.02, f"Enterprise birth rate by sector, {YEAR}",
            transform=ax.transAxes, color=INK_2, fontsize=10.5)
    fig.text(0.01, 0.01, "Source: Eurostat, Business demography (bd_size), NACE Rev. 2 "
             "sections. Germany 2024 values flagged as break in series.",
             fontsize=7.5, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_DIR / "insight4_birth_rate_by_sector.png", facecolor="white")
    plt.close(fig)
    return b


def fig_germany_births_vs_deaths(df):
    """Second chart: in Germany, deaths are higher than births in every sector."""
    d = df[(df["geo"] == "DE") & df["indic_sbs"].isin(["ENT_BRTHR_PC", "ENT_DTHR_PC"])]
    d = d.pivot_table(index="sector", columns="indic_sbs", values="value")
    d.columns = ["birth", "death"]
    d["net"] = d["birth"] - d["death"]
    d = d.sort_values("net", ascending=False)  # biggest loss at the bottom
    y = range(len(d))

    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=200)
    ax.hlines(y, d["birth"], d["death"], color=GREY_BAR, linewidth=2.5, zorder=1)
    ax.scatter(d["birth"], y, color=BLUE, s=60, zorder=3, label="Birth rate (opened)")
    ax.scatter(d["death"], y, color=ORANGE, s=60, zorder=3, label="Death rate (closed)")
    for i, (death, net) in enumerate(zip(d["death"], d["net"])):
        ax.text(death + 0.4, i, f"{net:+.1f}", color=ORANGE, ha="left", va="center",
                fontsize=9, fontweight="bold")

    tidy_y_axis(ax)
    ax.set_yticks(list(y))
    ax.set_yticklabels(d.index, fontsize=10.5, color=INK)
    ax.set_xlim(0, 19)
    ax.set_xlabel("% of active enterprises (number = births minus deaths)", color=INK_2)
    ax.legend(loc="lower right", frameon=False, fontsize=10.5)
    ax.set_title("In Germany, more businesses closed than opened in every sector",
                 loc="left", fontsize=14, fontweight="bold", color=INK, pad=22, x=-0.3)
    ax.text(-0.3, 1.02, f"Enterprise birth and death rates by sector, Germany, {YEAR}",
            transform=ax.transAxes, color=INK_2, fontsize=10.5)
    fig.text(0.01, 0.01, "Source: Eurostat, Business demography (bd_size). Germany 2024 "
             "values flagged as break in series; death rates are provisional.",
             fontsize=7.5, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_DIR / "insight4_germany_births_vs_deaths.png", facecolor="white")
    plt.close(fig)
    return d


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df = load()
    births = fig_birth_rate_by_sector(df)
    net = fig_germany_births_vs_deaths(df)
    print(births.round(1))
    print(net.round(1))
