"""Insight 4: interactive and animated sector charts (plotly). Saved as HTML in figures/.

1. insight4_sector_race.html      animated bars: birth rate by sector, Germany vs EU-27, 2021-2024
2. insight4_sector_bubbles.html   animated bubbles: birth rate vs death rate per sector
3. insight4_sector_explorer.html  pick a sector from a menu and see its trend 2021-2024
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

# Same look as the insight 3 interactive charts
DE_COLOR = "#D1495B"
EU_COLOR = "#1D86C9"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
GRID = "#E8E2D8"
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional", "d": "definition differs"}

YEARS = [2021, 2022, 2023, 2024]

SHORT = {
    "B": "Mining", "C": "Manufacturing", "D": "Energy supply", "E": "Water & waste",
    "F": "Construction", "G": "Wholesale & retail trade", "H": "Transport & storage",
    "I": "Hotels & restaurants", "J": "Information & communication", "K": "Finance & insurance",
    "L": "Real estate", "M": "Professional & scientific", "N": "Admin & support services",
    "P": "Education", "Q": "Health & social work", "R": "Arts & entertainment",
}
# Four broad groups, used for colours and the legend in the bubble chart
GROUPS = {
    "Industry & construction": (["B", "C", "D", "E", "F"], "#8C6D46"),
    "Trade, transport & hotels": (["G", "H", "I"], "#E08E2B"),
    "Business services": (["J", "K", "L", "M", "N"], "#3C8D7A"),
    "Education, health & culture": (["P", "Q", "R"], "#7A5BA6"),
}
GEO = {"DE": "Germany", "EU27_2020": "EU-27"}
# Only these sectors get a label in the bubble chart (the rest show their name on hover),
# so the labels do not overlap. Position chosen so close bubbles do not clash.
BUBBLE_LABELS = {"C": "top center", "Q": "bottom center", "D": "bottom center", "R": "top center"}

# Plays the animation once when the chart loads (readers can replay with the Play button)
AUTOPLAY = """
var gd = document.getElementById('{plot_id}');
setTimeout(function () {
  Plotly.animate(gd, null, {frame: {duration: 1400, redraw: true},
                            transition: {duration: 900, easing: 'cubic-in-out'},
                            fromcurrent: false, mode: 'immediate'});
}, 800);
"""

PLAY_BUTTONS = dict(
    type="buttons", direction="left", showactive=False, x=0, xanchor="left", y=-0.09,
    yanchor="top", pad=dict(r=10, t=0), bgcolor="white",
    buttons=[
        dict(label="▶ Play", method="animate",
             args=[None, {"frame": {"duration": 1400, "redraw": True},
                          "transition": {"duration": 900, "easing": "cubic-in-out"},
                          "fromcurrent": True, "mode": "immediate"}]),
        dict(label="❚❚ Pause", method="animate",
             args=[[None], {"frame": {"duration": 0, "redraw": False},
                            "transition": {"duration": 0}, "mode": "immediate"}]),
    ],
)


def flag_text(flag):
    text = ", ".join(FLAGS[c] for c in flag if c in FLAGS)
    return f"Eurostat note: {text}" if text else ""


def year_slider(prefix="Year: "):
    return dict(
        active=0, x=0.17, len=0.83, y=-0.06, yanchor="top", pad=dict(t=0),
        currentvalue=dict(prefix=prefix, xanchor="right", font=dict(size=18, color=INK)),
        transition=dict(duration=900, easing="cubic-in-out"),
        steps=[dict(label=str(y), method="animate",
                    args=[[str(y)], {"frame": {"duration": 900, "redraw": True},
                                     "transition": {"duration": 900}, "mode": "immediate"}])
               for y in YEARS],
    )


def layout(fig, title, subtitle, source, height):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b><br><span style='font-size:14px;color:{INK_2}'>{subtitle}</span>",
                   x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=21, color=INK)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=13),
        paper_bgcolor=BG, plot_bgcolor=BG, autosize=True,
        margin=dict(l=70, r=40, t=140, b=170),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
    )
    fig.add_annotation(text=source, xref="paper", yref="paper", x=0, y=0, yanchor="top",
                       yshift=-120, showarrow=False, xanchor="left", align="left",
                       font=dict(size=11, color=INK_2))


def load():
    df = pd.read_csv(DATA_DIR / "by_sector.csv")
    df = df[df["is_main_section"] == True].copy()  # noqa: E712
    df["flag"] = df["flag"].fillna("")
    df["sector"] = df["nace_r2"].map(SHORT)
    return df


def save(fig, name, autoplay=False):
    # height follows the iframe, so the same file fits the report and the slides
    fig.write_html(FIG_DIR / name, include_plotlyjs="directory", auto_play=False,
                   default_height="100%", default_width="100%",
                   post_script=AUTOPLAY if autoplay else None,
                   config={"displaylogo": False, "responsive": True})


# 1. Animated bar race ---------------------------------------------------------------------
def sector_race(df):
    b = df[df["indic_sbs"] == "ENT_BRTHR_PC"]
    # fixed order (by Germany 2024) so readers can watch each bar grow or shrink
    order = (b[(b["geo"] == "DE") & (b["time"] == 2024)]
             .sort_values("value")["sector"].tolist())

    def traces(year):
        out = []
        s = b[b["time"] == year].set_index(["geo", "sector"])
        for geo, color in [("EU27_2020", EU_COLOR), ("DE", DE_COLOR)]:
            vals = [s["value"].get((geo, sec), np.nan) for sec in order]
            other = "EU27_2020" if geo == "DE" else "DE"
            gaps = [s["value"].get(("DE", sec), np.nan) - s["value"].get(("EU27_2020", sec), np.nan)
                    for sec in order]
            flags = [flag_text(s["flag"].get((geo, sec), "")) for sec in order]
            out.append(go.Bar(
                y=order, x=vals, orientation="h", name=GEO[geo], marker_color=color,
                text=[f"{v:.1f}%" if pd.notna(v) else "n/a" for v in vals],
                textposition="outside", textfont=dict(size=11, color=color), cliponaxis=False,
                customdata=list(zip(gaps, flags)),
                hovertemplate=f"<b>%{{y}}</b> ({year})<br>{GEO[geo]}: <b>%{{x:.1f}}%</b> new businesses"
                              "<br>Germany minus EU-27: %{customdata[0]:+.1f} points"
                              "<br>%{customdata[1]}<extra></extra>"))
        return out

    fig = go.Figure(data=traces(YEARS[0]),
                    frames=[go.Frame(data=traces(y), name=str(y)) for y in YEARS])
    fig.update_layout(barmode="group", bargap=0.28, bargroupgap=0.05,
                      updatemenus=[PLAY_BUTTONS], sliders=[year_slider()],
                      legend=dict(orientation="h", x=1, xanchor="right", y=1.01, yanchor="bottom",
                                  title_text="Click to hide or show: "))
    fig.update_xaxes(range=[0, 19], ticksuffix="%", gridcolor=GRID, zeroline=False,
                     title="New businesses as % of all active businesses")
    fig.update_yaxes(showgrid=False, tickfont=dict(size=12))
    layout(fig, "Germany starts fewer businesses than the EU in almost every sector",
           "Enterprise birth rate by sector, 2021-2024. Press Play or drag the slider.",
           "Source: Eurostat, Business demography (bd_size), NACE Rev. 2 sections. "
           "Hover over a bar for the exact gap.<br>"
           "Germany's 2024 values are flagged as a break in series. "
           "EU-27 values for Mining and Water & waste are missing for 2021.", 900)
    save(fig, "insight4_sector_race.html", autoplay=True)


# 2. Animated bubble chart -----------------------------------------------------------------
def sector_bubbles(df):
    piv = df.pivot_table(index=["geo", "time", "nace_r2"], columns="indic_sbs",
                         values="value").reset_index()
    flags = df.pivot_table(index=["geo", "time", "nace_r2"], columns="indic_sbs",
                           values="flag", aggfunc="first").reset_index()
    piv = piv.merge(flags[["geo", "time", "nace_r2", "ENT_DTHR_PC"]]
                    .rename(columns={"ENT_DTHR_PC": "death_flag"}), on=["geo", "time", "nace_r2"])
    max_n = piv.groupby("geo")["ENT_NR"].max()

    def traces(year, first=False):
        out = []
        for geo in ["DE", "EU27_2020"]:
            for group, (codes, color) in GROUPS.items():
                s = piv[(piv["geo"] == geo) & (piv["time"] == year) & piv["nace_r2"].isin(codes)]
                s = s.set_index("nace_r2").reindex(codes)
                net = s["ENT_BRTHR_PC"] - s["ENT_DTHR_PC"]
                out.append(go.Scatter(
                    x=s["ENT_BRTHR_PC"], y=s["ENT_DTHR_PC"], mode="markers+text",
                    name=group, legendgroup=group, showlegend=(geo == "DE"),
                    visible=(geo == "DE") if first else None,
                    text=[SHORT[c] if c in BUBBLE_LABELS else "" for c in codes],
                    textposition=[BUBBLE_LABELS.get(c, "top center") for c in codes],
                    textfont=dict(size=12, color=INK),
                    marker=dict(size=s["ENT_NR"], sizemode="area", sizemin=6,
                                sizeref=2 * max_n[geo] / (48 ** 2), color=color,
                                opacity=0.78, line=dict(color="white", width=1.5)),
                    customdata=np.stack([s["ENT_NR"].fillna(0), net,
                                         [flag_text(f) if isinstance(f, str) else ""
                                          for f in s["death_flag"]]], axis=-1),
                    hovertext=[SHORT[c] for c in codes],
                    hovertemplate=f"<b>%{{hovertext}}</b> ({GEO[geo]}, {year})"
                                  "<br>Opened: <b>%{x:.1f}%</b>   Closed: <b>%{y:.1f}%</b>"
                                  "<br>Net change: <b>%{customdata[1]:+.1f} points</b>"
                                  "<br>Active businesses: %{customdata[0]:,.0f}"
                                  "<br>%{customdata[2]}<extra></extra>"))
        return out

    fig = go.Figure(data=traces(YEARS[0], first=True),
                    frames=[go.Frame(data=traces(y), name=str(y)) for y in YEARS])

    # background: the "more closures" zone above the diagonal
    lim = 18.5
    fig.add_shape(type="path", path=f"M 0 0 L {lim} {lim} L 0 {lim} Z",
                  fillcolor="rgba(209,73,91,0.07)", line_width=0, layer="below")
    fig.add_shape(type="line", x0=0, y0=0, x1=lim, y1=lim,
                  line=dict(color=INK_2, width=1.3, dash="dot"), layer="below")
    fig.add_annotation(x=2.2, y=17.3, text="<b>Shrinking</b><br>more closed than opened",
                       showarrow=False, font=dict(color=DE_COLOR, size=13), align="left",
                       xanchor="left")
    fig.add_annotation(x=17.8, y=1.5, text="<b>Growing</b><br>more opened than closed",
                       showarrow=False, font=dict(color="#3C8D7A", size=13), align="right",
                       xanchor="right")

    n = len(GROUPS)
    geo_buttons = [
        dict(label="Germany", method="update",
             args=[{"visible": [True] * n + [False] * n}]),
        dict(label="EU-27", method="update",
             args=[{"visible": [False] * n + [True] * n}]),
    ]
    fig.update_layout(
        updatemenus=[PLAY_BUTTONS,
                     dict(type="buttons", direction="right", x=0, xanchor="left", y=1.01,
                          yanchor="bottom", buttons=geo_buttons, bgcolor="white", active=0)],
        sliders=[year_slider()],
        legend=dict(orientation="v", x=1.01, xanchor="left", y=1, yanchor="top",
                    title_text="Sector group<br><span style='font-size:11px'>(click to hide)</span>",
                    itemsizing="constant"),
    )
    fig.update_xaxes(range=[0, lim], ticksuffix="%", gridcolor=GRID, zeroline=False,
                     title="Opened: birth rate (% of active businesses)")
    fig.update_yaxes(range=[0, lim], ticksuffix="%", gridcolor=GRID, zeroline=False,
                     title="Closed: death rate (% of active businesses)")
    layout(fig, "In 2024, every German sector moved into the shrinking zone",
           "Each bubble is a sector (hover to see its name). Bubble size = number of active businesses. "
           "Switch between Germany and the EU-27.",
           "Source: Eurostat, Business demography (bd_size). Death rates for 2024 are provisional, "
           "and Germany's 2023-2024 values<br>are flagged as a break in series, "
           "so part of the 2024 jump may come from changes in how the data was collected.", 860)
    fig.update_layout(margin=dict(r=210))
    save(fig, "insight4_sector_bubbles.html", autoplay=True)


# 3. Sector explorer (dropdown) ------------------------------------------------------------
def sector_explorer(df):
    d = df[df["indic_sbs"].isin(["ENT_BRTHR_PC", "ENT_DTHR_PC"])]
    sectors = sorted(SHORT.values())
    start = sectors.index("Manufacturing")
    lines = [("DE", "ENT_BRTHR_PC", "Germany: opened", DE_COLOR, "solid"),
             ("DE", "ENT_DTHR_PC", "Germany: closed", DE_COLOR, "dot"),
             ("EU27_2020", "ENT_BRTHR_PC", "EU-27: opened", EU_COLOR, "solid"),
             ("EU27_2020", "ENT_DTHR_PC", "EU-27: closed", EU_COLOR, "dot")]

    fig = go.Figure()
    for i, sec in enumerate(sectors):
        for geo, ind, name, color, dash in lines:
            s = d[(d["sector"] == sec) & (d["geo"] == geo) & (d["indic_sbs"] == ind)]
            s = s.sort_values("time")
            fig.add_trace(go.Scatter(
                x=s["time"], y=s["value"], name=name, visible=(i == start),
                mode="lines+markers", line=dict(color=color, width=3.5, dash=dash),
                marker=dict(size=10, color=color,
                            symbol=["circle-open" if "b" in f else "circle" for f in s["flag"]]),
                customdata=[flag_text(f) for f in s["flag"]],
                hovertemplate=f"<b>{name}</b><br>%{{x}}: <b>%{{y:.1f}}%</b><br>"
                              "%{customdata}<extra></extra>"))

    k = len(lines)
    buttons = [dict(label=sec, method="update",
                    args=[{"visible": [j // k == i for j in range(len(sectors) * k)]},
                          {"title.text": f"<b>{sec}: businesses opened vs. closed</b><br>"
                                         f"<span style='font-size:14px;color:{INK_2}'>"
                                         "Germany vs. EU-27, % of active businesses, 2021-2024</span>"}])
               for i, sec in enumerate(sectors)]
    fig.update_layout(
        updatemenus=[dict(type="dropdown", direction="down", x=0, xanchor="left", y=1.02,
                          yanchor="bottom", buttons=buttons, active=start, bgcolor="white",
                          showactive=True)],
        legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="bottom"),
        hovermode="x unified",
    )
    fig.update_xaxes(tickvals=YEARS, showgrid=False, range=[2020.7, 2024.3])
    fig.update_yaxes(ticksuffix="%", gridcolor=GRID, zeroline=False, rangemode="tozero",
                     title="% of active businesses")
    layout(fig, "Manufacturing: businesses opened vs. closed",
           "Germany vs. EU-27, % of active businesses, 2021-2024",
           "Source: Eurostat, Business demography (bd_size). Pick any sector from the menu. "
           "Solid line = opened, dotted line = closed.<br>"
           "Hollow dot = Eurostat flags a break in series. 2024 death rates are provisional.", 600)
    fig.update_layout(margin=dict(b=110))
    fig.layout.annotations[-1].yshift = -60
    save(fig, "insight4_sector_explorer.html")


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df = load()
    sector_race(df)
    sector_bubbles(df)
    sector_explorer(df)
    print("Saved: figures/insight4_sector_race.html, figures/insight4_sector_bubbles.html, "
          "figures/insight4_sector_explorer.html")
