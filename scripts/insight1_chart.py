"""
Insight 1: The birth rate gap (Germany vs. EU-27)
Owner: Daniel Karumanchi

Reads:  data/birth_death_by_country.csv
Saves:  figures/fig1_birth_rate_2024.png
        figures/insight1_births_vs_deaths.png
"""

from pathlib import Path
import pandas as pd
# pyrefly: ignore[missing-import]
import matplotlib.pyplot as plt

# 1. Paths (run from the main repository folder)
DATA_PATH = Path("data/birth_death_by_country.csv")
FIG_DIR = Path("figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# 2. Consistent color palette (matching Insight 3 & 4)
COLOR_DE = "#1f77b4"      # Blue highlight for Germany
COLOR_EU = "#4d4d4d"      # Dark grey for EU-27 benchmark
COLOR_OTHER = "#d3d3d3"   # Light grey for other EU countries
COLOR_DEATH = "#ff7f0e"   # Orange for enterprise death rate


def load_and_pivot_data(csv_path: Path) -> pd.DataFrame:
    """Reshape Eurostat long-format data into a wide table with birth_rate and death_rate columns per country for 2024."""
    df = pd.read_csv(csv_path)

    # Filter for 2024
    if "time" in df.columns:
        df_2024 = df[df["time"].astype(str).str.contains("2024")].copy()
    else:
        raise ValueError(f"Expected 'time' column in {df.columns}")

    # Standardize country label column
    country_col = "geo_label" if "geo_label" in df_2024.columns else "geo"
    
    # Check indicator label column
    indic_col = "indic_sbs_label" if "indic_sbs_label" in df_2024.columns else "indic_sbs"

    # Filter for birth rate and death rate indicators
    # Eurostat labels typically contain 'birth' and 'death' (e.g., 'Birth rate of enterprise population (%)')
    df_2024["indicator_type"] = "other"
    df_2024.loc[df_2024[indic_col].astype(str).str.contains("birth|born", case=False, na=False), "indicator_type"] = "birth_rate"
    df_2024.loc[df_2024[indic_col].astype(str).str.contains("death|closure", case=False, na=False), "indicator_type"] = "death_rate"

    filtered = df_2024[df_2024["indicator_type"] != "other"].copy()
    filtered["value"] = pd.to_numeric(filtered["value"], errors="coerce")

    # Pivot so each country has a birth_rate and death_rate column
    pivoted = filtered.pivot_table(
        index=country_col,
        columns="indicator_type",
        values="value",
        aggfunc="first"
    ).reset_index()

    pivoted = pivoted.rename(columns={country_col: "country"})
    
    if "birth_rate" not in pivoted.columns:
        raise ValueError(f"Could not find birth rate indicator in {df[indic_col].unique()}")

    return pivoted.dropna(subset=["birth_rate"])


def plot_birth_rate_ranking(df_2024: pd.DataFrame) -> None:
    """Chart 1: Horizontal bar chart of 2024 enterprise birth rates across EU countries."""
    d = df_2024.sort_values("birth_rate", ascending=True).reset_index(drop=True)

    colors = []
    for c in d["country"].astype(str):
        if c in ("Germany", "DE", "Deutschland"):
            colors.append(COLOR_DE)
        elif "EU" in c or "European Union" in c:
            colors.append(COLOR_EU)
        else:
            colors.append(COLOR_OTHER)

    fig, ax = plt.subplots(figsize=(9, 8), dpi=300)
    bars = ax.barh(d["country"], d["birth_rate"], color=colors, height=0.72)

    for idx, (bar, country, val) in enumerate(zip(bars, d["country"].astype(str), d["birth_rate"])):
        is_highlight = (
            country in ("Germany", "DE", "Deutschland")
            or "EU" in country
            or "European Union" in country
            or idx == 0
            or idx == len(d) - 1
        )
        if is_highlight:
            weight = "bold" if (country in ("Germany", "DE") or "EU" in country) else "normal"
            text_color = COLOR_DE if country in ("Germany", "DE") else "#222222"
            ax.text(
                val + 0.2,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%",
                va="center",
                ha="left",
                fontsize=9.5,
                fontweight=weight,
                color=text_color,
            )

    ax.set_xlabel("Enterprise birth rate (% of active enterprises, 2024)", fontsize=10.5)
    ax.set_title(
        "Germany's business birth rate (7.8%) trails the EU-27 average (10.4%)",
        fontsize=13,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.set_xlim(0, d["birth_rate"].max() * 1.14)

    fig.text(
        0.01,
        0.01,
        "Source: Eurostat (bd_size), 2024. Note: Germany 2024 values marked as break in series.",
        fontsize=8.5,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])

    out_file = FIG_DIR / "fig1_birth_rate_2024.png"
    plt.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f"Saved {out_file}")


def plot_births_vs_deaths(df_2024: pd.DataFrame) -> None:
    """Chart 2: Dumbbell chart comparing 2024 birth rate vs. death rate across countries."""
    if "death_rate" not in df_2024.columns or df_2024["death_rate"].isna().all():
        print("Skipping insight1_births_vs_deaths.png (no death_rate column found).")
        return

    d = df_2024.dropna(subset=["birth_rate", "death_rate"]).copy()
    d["net_rate"] = d["birth_rate"] - d["death_rate"]
    d = d.sort_values("net_rate", ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(9, 8), dpi=300)

    for idx, row in d.iterrows():
        c = str(row["country"])
        is_de = c in ("Germany", "DE", "Deutschland")
        is_eu = "EU" in c or "European Union" in c
        line_color = COLOR_DE if is_de else ("#666666" if is_eu else "#cccccc")
        line_width = 2.6 if (is_de or is_eu) else 1.2
        ax.plot(
            [row["birth_rate"], row["death_rate"]],
            [idx, idx],
            color=line_color,
            linewidth=line_width,
            zorder=2,
        )

    ax.scatter(
        d["birth_rate"],
        range(len(d)),
        color=COLOR_DE,
        s=55,
        label="Birth rate (new openings)",
        zorder=3,
    )
    ax.scatter(
        d["death_rate"],
        range(len(d)),
        color=COLOR_DEATH,
        s=55,
        label="Death rate (closures, provisional)",
        zorder=3,
    )

    ax.set_yticks(range(len(d)))
    ax.set_yticklabels(d["country"])
    for label in ax.get_yticklabels():
        if label.get_text() in ("Germany", "DE", "EU-27", "European Union - 27 countries (from 2020)"):
            label.set_fontweight("bold")

    ax.set_xlabel("Share of active enterprises (%, 2024)", fontsize=10.5)
    ax.set_title(
        "Fewer start-ups, more closures: enterprise birth vs. death rates (2024)",
        fontsize=12.5,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.legend(frameon=False, loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    fig.text(
        0.01,
        0.01,
        "Source: Eurostat (bd_size), 2024. Note: 2024 death rates are provisional; Germany marked as break in series.",
        fontsize=8.5,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])

    out_file = FIG_DIR / "insight1_births_vs_deaths.png"
    plt.savefig(out_file, dpi=300)
    plt.close(fig)
    print(f"Saved {out_file}")


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cannot find {DATA_PATH}. Run 'py scripts/get_data.py' from the root folder first."
        )

    df_2024 = load_and_pivot_data(DATA_PATH)
    plot_birth_rate_ranking(df_2024)
    plot_births_vs_deaths(df_2024)


if __name__ == "__main__":
    main()