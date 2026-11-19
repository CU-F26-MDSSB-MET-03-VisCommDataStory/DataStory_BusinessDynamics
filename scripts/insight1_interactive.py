"""
Insight 1: The official numbers — Germany's birth rate gap (Interactive)
Owner: Daniel Karumanchi

Reads:  data/birth_death_by_country.csv
Saves:  figures/insight1_interactive_ranking.html
        figures/insight1_interactive_dumbbell.html
"""

from pathlib import Path

import pandas as pd
# pyrefly: ignore[missing-import]
import plotly.graph_objects as go

DATA_PATH = Path("data/birth_death_by_country.csv")
FIG_DIR = Path("figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Use local plotly.min.js if it exists in figures/ (matches _quarto.yml), else CDN
PLOTLY_JS = "plotly.min.js" if (FIG_DIR / "plotly.min.js").exists() else "cdn"

# Consistent team palette
COLOR_DE = "#3c00ff"      # Red for Germany / Birth rate
COLOR_EU = "#002feb"      # Blue for EU-27
COLOR_PEERS = "#7fa8c9"   # Soft blue for France, Spain, Italy
COLOR_OTHER = "#d3d3d3"   # Light grey for other EU countries
COLOR_DEATH = "#D1495B"   # Red for Death rate / Net loss
COLOR_POS = "#2ca02c"     # Green for Net gain


def load_2024_data(csv_path: Path) -> pd.DataFrame:
    """Load Eurostat long-format CSV and pivot 2024 birth & death rates by country."""
    df = pd.read_csv(csv_path)
    df_2024 = df[df["time"].astype(str).str.contains("2024")].copy()

    country_col = "geo_label" if "geo_label" in df_2024.columns else "geo"
    indic_col = "indic_sbs_label" if "indic_sbs_label" in df_2024.columns else "indic_sbs"

    df_2024["indicator_type"] = "other"
    df_2024.loc[
        df_2024[indic_col].astype(str).str.contains("birth|born", case=False, na=False),
        "indicator_type",
    ] = "birth_rate"
    df_2024.loc[
        df_2024[indic_col].astype(str).str.contains("death|closure", case=False, na=False),
        "indicator_type",
    ] = "death_rate"

    filtered = df_2024[df_2024["indicator_type"] != "other"].copy()
    filtered["value"] = pd.to_numeric(filtered["value"], errors="coerce")

    pivoted = (
        filtered.pivot_table(
            index=country_col,
            columns="indicator_type",
            values="value",
            aggfunc="first",
        )
        .reset_index()
        .rename(columns={country_col: "country"})
    )

    pivoted["country"] = pivoted["country"].replace(
        {"European Union - 27 countries (from 2020)": "EU-27"}
    )
    pivoted = pivoted.dropna(subset=["birth_rate"]).copy()
    if "death_rate" in pivoted.columns:
        pivoted["net_rate"] = pivoted["birth_rate"] - pivoted["death_rate"]
    return pivoted


def get_bar_colors(countries: pd.Series, metric: str) -> list[str]:
    """Color Germany, EU-27, and key peer economies (France, Spain, Italy)."""
    colors = []
    for c in countries.astype(str):
        if c in ("Germany", "DE"):
            colors.append(COLOR_DE if metric != "death_rate" else COLOR_DEATH)
        elif "EU" in c:
            colors.append(COLOR_EU)
        elif c in ("France", "Spain", "Italy"):
            colors.append(COLOR_PEERS)
        else:
            colors.append(COLOR_OTHER)
    return colors


def make_interactive_ranking(df: pd.DataFrame) -> None:
    """Interactive horizontal bar chart with buttons to switch Birth / Death / Net."""
    d_birth = df.sort_values("birth_rate", ascending=True)
    d_death = df.dropna(subset=["death_rate"]).sort_values("death_rate", ascending=True)
    d_net = df.dropna(subset=["net_rate"]).sort_values("net_rate", ascending=True)

    eu_row = df[df["country"].str.contains("EU", na=False)]
    eu_birth = float(eu_row["birth_rate"].iloc[0]) if not eu_row.empty else 10.4
    eu_death = (
        float(eu_row["death_rate"].iloc[0])
        if not eu_row.empty and "death_rate" in eu_row
        else None
    )

    fig = go.Figure()

    # Trace 0: Birth Rate
    fig.add_trace(
        go.Bar(
            y=d_birth["country"],
            x=d_birth["birth_rate"],
            orientation="h",
            marker_color=get_bar_colors(d_birth["country"], "birth_rate"),
            text=[f"{v:.1f}%" for v in d_birth["birth_rate"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Birth rate (2024): <b>%{x:.1f}%</b><extra></extra>",
            visible=True,
            name="Birth rate",
        )
    )

    # Trace 1: Death Rate
    fig.add_trace(
        go.Bar(
            y=d_death["country"],
            x=d_death["death_rate"],
            orientation="h",
            marker_color=get_bar_colors(d_death["country"], "death_rate"),
            text=[f"{v:.1f}%" for v in d_death["death_rate"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Death rate (2024, provisional): <b>%{x:.1f}%</b><extra></extra>",
            visible=False,
            name="Death rate",
        )
    )

    # Trace 2: Estimated Net Balance (Births - Deaths)
    net_colors = [
        COLOR_DE
        if c == "Germany"
        else (COLOR_EU if "EU" in c else (COLOR_POS if v >= 0 else COLOR_DEATH))
        for c, v in zip(d_net["country"], d_net["net_rate"])
    ]
    fig.add_trace(
        go.Bar(
            y=d_net["country"],
            x=d_net["net_rate"],
            orientation="h",
            marker_color=net_colors,
            text=[f"{v:+.1f} pp" for v in d_net["net_rate"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Estimated net balance (Births − Deaths): <b>%{x:+.1f} pp</b><extra></extra>",
            visible=False,
            name="Estimated net balance",
        )
    )

    buttons = [
        {
            "label": "Birth Rate (2024)",
            "method": "update",
            "args": [
                {"visible": [True, False, False]},
                {
                    "title": "Official Eurostat numbers: Germany's 2024 birth rate (7.8%) trails the EU-27 (10.4%)",
                    "xaxis.title": "Enterprise birth rate (% of active enterprises, 2024)",
                    "shapes": [
                        {
                            "type": "line",
                            "x0": eu_birth,
                            "x1": eu_birth,
                            "y0": -0.5,
                            "y1": len(d_birth) - 0.5,
                            "line": {"color": COLOR_EU, "width": 1.5, "dash": "dash"},
                        }
                    ],
                },
            ],
        },
        {
            "label": "Death Rate (2024)",
            "method": "update",
            "args": [
                {"visible": [False, True, False]},
                {
                    "title": "Official Eurostat numbers: Enterprise death rates across the EU (2024, provisional)",
                    "xaxis.title": "Enterprise death rate (% of active enterprises, 2024)",
                    "shapes": (
                        [
                            {
                                "type": "line",
                                "x0": eu_death,
                                "x1": eu_death,
                                "y0": -0.5,
                                "y1": len(d_death) - 0.5,
                                "line": {"color": COLOR_EU, "width": 1.5, "dash": "dash"},
                            }
                        ]
                        if eu_death is not None
                        else []
                    ),
                },
            ],
        },
        {
            "label": "Estimated Net Balance",
            "method": "update",
            "args": [
                {"visible": [False, False, True]},
                {
                    "title": "Official Eurostat numbers: Estimated net balance (Births minus Deaths, 2024)",
                    "xaxis.title": "Estimated net balance (percentage points, 2024)",
                    "shapes": [
                        {
                            "type": "line",
                            "x0": 0,
                            "x1": 0,
                            "y0": -0.5,
                            "y1": len(d_net) - 0.5,
                            "line": {"color": "#222222", "width": 1.5, "dash": "solid"},
                        }
                    ],
                },
            ],
        },
    ]

    fig.update_layout(
        title={
            "text": "Official Eurostat numbers: Germany's 2024 birth rate (7.8%) trails the EU-27 (10.4%)",
            "x": 0.01,
            "font": {"size": 15},
        },
        updatemenus=[
            {
                "type": "buttons",
                "direction": "right",
                "x": 0.01,
                "y": 1.08,
                "xanchor": "left",
                "yanchor": "top",
                "buttons": buttons,
                "bgcolor": "#f4f4f4",
                "bordercolor": "#cccccc",
            }
        ],
        shapes=[
            {
                "type": "line",
                "x0": eu_birth,
                "x1": eu_birth,
                "y0": -0.5,
                "y1": len(d_birth) - 0.5,
                "line": {"color": COLOR_EU, "width": 1.5, "dash": "dash"},
            }
        ],
        xaxis={
            "title": "Enterprise birth rate (% of active enterprises, 2024)",
            "showgrid": True,
            "gridcolor": "#eeeeee",
        },
        yaxis={"title": "", "automargin": True},
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=780,
        margin={"l": 140, "r": 50, "t": 110, "b": 100},
        annotations=[
            {
                "text": "Source: Eurostat (bd_size), 2024. Blue/Red = Germany; light blue = France, Spain, Italy; dark grey = EU-27. Germany 2024 is a break in series.",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.11,
                "xanchor": "left",
                "yanchor": "top",
                "showarrow": False,
                "font": {"size": 11, "color": "#555555"},
            }
        ],
    )

    out_path = FIG_DIR / "insight1_interactive_ranking.html"
    fig.write_html(out_path, include_plotlyjs=PLOTLY_JS, full_html=True)
    print(f"Saved {out_path}")


def make_interactive_dumbbell(df: pd.DataFrame) -> None:
    """Interactive dumbbell chart comparing 2024 birth rate vs. death rate."""
    d = df.dropna(subset=["birth_rate", "death_rate"]).copy()
    d["net_rate"] = d["birth_rate"] - d["death_rate"]
    d = d.sort_values("net_rate", ascending=True).reset_index(drop=True)

    fig = go.Figure()

    # Connecting segments
    for _, row in d.iterrows():
        c = str(row["country"])
        is_highlight = c in ("Germany", "EU-27", "France", "Spain", "Italy")
        line_color = COLOR_DE if c == "Germany" else ("#555555" if c == "EU-27" else "#cccccc")
        fig.add_trace(
            go.Scatter(
                x=[row["birth_rate"], row["death_rate"]],
                y=[c, c],
                mode="lines",
                line={"color": line_color, "width": 3 if is_highlight else 1.5},
                hoverinfo="skip",
                showlegend=False,
            )
        )

    # Birth rate dots (blue): show only Birth rate + Estimated net balance
    fig.add_trace(
        go.Scatter(
            x=d["birth_rate"],
            y=d["country"],
            mode="markers",
            name="Birth rate (new openings)",
            marker={"color": COLOR_DE, "size": 10},
            customdata=d[["net_rate"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Birth rate: <b>%{x:.1f}%</b><br>"
                "Estimated net balance: <b>%{customdata[0]:+.1f} pp</b>"
                "<extra></extra>"
            ),
        )
    )

    # Death rate dots (red): show only Death rate + Estimated net balance
    fig.add_trace(
        go.Scatter(
            x=d["death_rate"],
            y=d["country"],
            mode="markers",
            name="Death rate (closures, provisional)",
            marker={"color": COLOR_DEATH, "size": 10},
            customdata=d[["net_rate"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Death rate: <b>%{x:.1f}%</b><br>"
                "Estimated net balance: <b>%{customdata[0]:+.1f} pp</b>"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title={
            "text": "On paper, closures outpace openings in Germany (2024)",
            "x": 0.01,
            "font": {"size": 15},
        },
        xaxis={
            "title": "Share of active enterprises (%, 2024)",
            "showgrid": True,
            "gridcolor": "#eeeeee",
        },
        yaxis={"title": "", "automargin": True},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=760,
        margin={"l": 140, "r": 40, "t": 90, "b": 100},
        annotations=[
            {
                "text": "Source: Eurostat (bd_size), 2024. Sorted by estimated net balance (Births − Deaths). Hover over any point for exact figures.",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.11,
                "xanchor": "left",
                "yanchor": "top",
                "showarrow": False,
                "font": {"size": 11, "color": "#555555"},
            }
        ],
    )

    out_path = FIG_DIR / "insight1_interactive_dumbbell.html"
    fig.write_html(out_path, include_plotlyjs=PLOTLY_JS, full_html=True)
    print(f"Saved {out_path}")


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cannot find {DATA_PATH}. Run 'py scripts/get_data.py' first."
        )
    df_2024 = load_2024_data(DATA_PATH)
    make_interactive_ranking(df_2024)
    make_interactive_dumbbell(df_2024)


if __name__ == "__main__":
    main()