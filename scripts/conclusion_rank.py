"""Conclusion: rank of Germany, France, Spain and Italy by new businesses, all vs with employees."""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

DE_COLOR = "#D1495B"
OTHER = "#9AA3AD"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
FONT = "Inter, Segoe UI, Arial, sans-serif"
NAMES = {"DE": "Germany", "FR": "France", "ES": "Spain", "IT": "Italy"}
YEARS = [2021, 2022, 2023, 2024]
LEFT, RIGHT = 0, 1


def load():
    d = pd.read_csv(DATA_DIR / "by_size_countries.csv")
    d = d[(d["indic_sbs"] == "ENT_BRTH_NR") & d["geo"].isin(NAMES)]
    b = d.pivot_table(index=["time", "geo"], columns="sizeclas", values="value")
    b["with_employees"] = b[["1-4", "5-9", "GE10"]].sum(axis=1, min_count=3)
    return b[["TOTAL", "with_employees"]].rename(columns={"TOTAL": "all"})


def traces(b, year):
    y = b.loc[year]
    rank_all = y["all"].rank(ascending=False).astype(int)
    rank_emp = y["with_employees"].rank(ascending=False).astype(int)
    out = []
    for geo in ["FR", "IT", "ES", "DE"]:
        de = geo == "DE"
        color = DE_COLOR if de else OTHER
        name = NAMES[geo]
        out.append(go.Scatter(
            x=[LEFT, RIGHT], y=[rank_all[geo], rank_emp[geo]], mode="lines+markers+text",
            line=dict(color=color, width=6 if de else 2.5), marker=dict(size=16 if de else 11, color=color),
            text=[f"{name}  {y.loc[geo, 'all']:,.0f}", f"{y.loc[geo, 'with_employees']:,.0f}  {name}"],
            textposition=["middle left", "middle right"],
            textfont=dict(size=16 if de else 14, color=color),
            hovertemplate=[f"<b>{name}</b>, {year}<br>All new businesses: {y.loc[geo, 'all']:,.0f} "
                           f"(rank {rank_all[geo]} of 4)<extra></extra>",
                           f"<b>{name}</b>, {year}<br>New firms with employees: "
                           f"{y.loc[geo, 'with_employees']:,.0f} (rank {rank_emp[geo]} of 4)<extra></extra>"],
            showlegend=False))
    return out


def build(b):
    fig = go.Figure(data=traces(b, YEARS[-1]),
                    frames=[go.Frame(name=str(t), data=traces(b, t),
                                     layout=dict(title_text=title(t))) for t in YEARS])
    buttons = [dict(label=str(t), method="animate",
                    args=[[str(t)], dict(mode="immediate", frame=dict(duration=400, redraw=True),
                                         transition=dict(duration=300))]) for t in YEARS]
    fig.update_layout(
        title=dict(text=title(YEARS[-1]), x=0.02, xanchor="left", y=0.97, yanchor="top",
                   font=dict(size=21, color=INK)),
        font=dict(family=FONT, color=INK, size=13), paper_bgcolor=BG, plot_bgcolor=BG,
        height=600, margin=dict(l=40, r=40, t=150, b=90),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
        xaxis=dict(visible=False, range=[-0.75, 1.75]),
        yaxis=dict(visible=False, range=[4.6, 0.4]),
        updatemenus=[dict(type="buttons", direction="right", x=0.98, xanchor="right", y=1.12,
                          yanchor="bottom", bgcolor="white", buttons=buttons, active=len(YEARS) - 1)],
        annotations=[
            dict(text="<b>All new businesses</b>", x=LEFT, y=0.4, showarrow=False, yanchor="bottom",
                 font=dict(size=15, color=INK_2)),
            dict(text="<b>Only new firms with employees</b>", x=RIGHT, y=0.4, showarrow=False,
                 yanchor="bottom", font=dict(size=15, color=INK_2)),
            dict(text="Source: Eurostat, Business demography by size class (bd_size). Rank 1 = most new businesses "
                      "among the four countries.<br>Germany 2024 and several 2021-2022 values for France, Spain "
                      "and Italy are flagged as a break in series.",
                 xref="paper", yref="paper", x=0, y=0, yshift=-50, xanchor="left", yanchor="top",
                 showarrow=False, align="left", font=dict(size=11, color=INK_2)),
        ],
    )
    return fig


def title(year):
    return (f"<b>Same data, different counting: Germany goes from last to first</b><br>"
            f"<span style='font-size:14px;color:{INK_2}'>New businesses in {year}, Germany, France, Spain "
            f"and Italy. Use the buttons to change the year.</span>")


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    b = load()
    print(b)
    build(b).write_html(FIG_DIR / "conclusion_rank.html", include_plotlyjs="directory", auto_play=False,
                        config={"displaylogo": False})
    print("Saved figures/conclusion_rank.html")
