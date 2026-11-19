"""Insight 5: Germany vs France, Spain and Italy - interactive charts (plotly). Saved as HTML in figures/.

1. insight5_country_births.html   new businesses in 2024, split into one-person firms and firms
                                  with employees. Buttons switch between three views.
2. insight5_size_mix.html         what the business register is made of: share of active
                                  businesses by company size, 2021-2024 (year slider)

Needs data/by_size_countries.csv and data/population.csv (python scripts/insight5_data.py).
Run from the main folder:  python scripts/insight5_interactive.py
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

# Same look as the insight 3 and 4 interactive charts
DE_COLOR = "#D1495B"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
GRID = "#E8E2D8"
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional", "d": "definition differs"}

# One-person firms in coral (as the side businesses in insight 2), firms with employees in blues
SIZE_COLORS = {"0": "#E8A598", "1-4": "#9DB4C9", "5-9": "#5F82A3", "GE10": "#2F4B66"}
SIZE_NAMES = {"0": "No employees (one-person firm)", "1-4": "1-4 employees",
              "5-9": "5-9 employees", "GE10": "10+ employees"}
EMPLOYER_COLOR = "#3E5F80"

GEO = {"DE": "Germany", "FR": "France", "ES": "Spain", "IT": "Italy", "EU27_2020": "EU-27"}
YEARS = [2021, 2022, 2023, 2024]
YEAR = 2024
SOURCE = ("Source: Eurostat, business demography by size class (bd_size)"
          " and population on 1 January (demo_gind).")


def label(geo):
    # Germany is highlighted in every chart, as in the other insights
    name = GEO[geo]
    return f"<b><span style='color:{DE_COLOR}'>{name}</span></b>" if geo == "DE" else name


def flag_text(flag):
    text = ", ".join(FLAGS[c] for c in str(flag) if c in FLAGS)
    return f"<br><i>Eurostat note: {text}</i>" if text else ""


def layout(fig, title, subtitle, source, bottom=150, top=150):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b><br><span style='font-size:14px;color:{INK_2}'>{subtitle}</span>",
                   x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=21, color=INK)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=13),
        paper_bgcolor=BG, plot_bgcolor=BG, autosize=True,
        margin=dict(l=110, r=40, t=top, b=bottom),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
    )
    return dict(text=source, xref="paper", yref="paper", x=0, y=0, yanchor="top",
                yshift=-(bottom - 30), showarrow=False, xanchor="left", align="left",
                font=dict(size=11, color=INK_2))


def save(fig, name):
    # height follows the iframe, so the same file fits the report and the slides.
    # The page loads figures/plotly.min.js, which is already in the repo (plotly.js 3.5.0).
    fig.write_html(FIG_DIR / name, include_plotlyjs="plotly.min.js", full_html=True,
                   auto_play=False, default_height="100%", default_width="100%",
                   config={"displaylogo": False, "responsive": True, "displayModeBar": False})
    print(f"  -> saved figures/{name}")


def load():
    df = pd.read_csv(DATA_DIR / "by_size_countries.csv", dtype={"sizeclas": str})
    df["flag"] = df["flag"].fillna("")
    pop = pd.read_csv(DATA_DIR / "population.csv")
    return df, pop


def value(df, geo, size, ind, year):
    row = df[(df.geo == geo) & (df.sizeclas == size) & (df.indic_sbs == ind) & (df.time == year)]
    return float(row["value"].iloc[0]), row["flag"].iloc[0]


# 1. New businesses: one-person firms vs firms with employees ---------------------------------
def country_births(df, pop):
    countries = ["DE", "FR", "ES", "IT"]
    rows = []
    for geo in countries:
        total, flag = value(df, geo, "TOTAL", "ENT_BRTH_NR", YEAR)
        solo, _ = value(df, geo, "0", "ENT_BRTH_NR", YEAR)
        prev_total, _ = value(df, geo, "TOTAL", "ENT_BRTH_NR", YEAR - 1)
        prev_solo, _ = value(df, geo, "0", "ENT_BRTH_NR", YEAR - 1)
        people = pop[(pop.geo == geo) & (pop.time == YEAR)]["value"].iloc[0]
        rows.append(dict(geo=geo, name=label(geo), total=total, solo=solo, emp=total - solo,
                         prev_emp=prev_total - prev_solo, flag=flag,
                         per1000=(total - solo) / people * 1000))
    t = pd.DataFrame(rows).set_index("geo")

    def order(col):
        return list(t.sort_values(col, ascending=False)["name"])

    k = lambda x: f"{x / 1000:,.0f}k"  # noqa: E731
    fig = go.Figure()
    fig.add_trace(go.Bar(  # 0: firms with employees
        y=t["name"], x=t["emp"], orientation="h", name="With employees",
        marker_color=EMPLOYER_COLOR, text=[k(v) for v in t["emp"]], textposition="inside",
        insidetextanchor="middle", textfont=dict(color="white", size=13),
        customdata=list(zip(t["emp"] / t["total"] * 100, t["prev_emp"], t["flag"].map(flag_text))),
        hovertemplate="<b>%{y}</b>, " + str(YEAR) + "<br>New firms with employees: <b>%{x:,.0f}</b>"
                      "<br>(%{customdata[0]:.0f}% of all new businesses)"
                      "<br>" + str(YEAR - 1) + ": %{customdata[1]:,.0f}%{customdata[2]}<extra></extra>"))
    fig.add_trace(go.Bar(  # 1: one-person firms
        y=t["name"], x=t["solo"], orientation="h", name="No employees (one-person firm)",
        marker_color=SIZE_COLORS["0"], text=[k(v) for v in t["solo"]], textposition="inside",
        insidetextanchor="middle", textfont=dict(color=INK, size=13),
        customdata=list(zip(t["solo"] / t["total"] * 100, t["total"])),
        hovertemplate="<b>%{y}</b>, " + str(YEAR) + "<br>New one-person firms: <b>%{x:,.0f}</b>"
                      "<br>(%{customdata[0]:.0f}% of all %{customdata[1]:,.0f} new businesses)"
                      "<extra></extra>"))
    fig.add_trace(go.Bar(  # 2: firms with employees per 1,000 residents
        y=t["name"], x=t["per1000"], orientation="h", name="With employees, per 1,000 residents",
        marker_color=EMPLOYER_COLOR, visible=False, showlegend=False,
        text=[f"{v:.2f}" for v in t["per1000"]],
        textposition="outside", textfont=dict(color=INK, size=13), cliponaxis=False,
        hovertemplate="<b>%{y}</b>, " + str(YEAR) + "<br>New firms with employees"
                      " per 1,000 residents: <b>%{x:.2f}</b><extra></extra>"))

    ratio = t.loc["FR", "total"] / t.loc["DE", "total"]
    title = "France's start-up lead is made of one-person firms"
    hint = f"New businesses in {YEAR}. Use the buttons to change what is counted."

    def heading(msg):
        # the key message sits under the title, so it never covers the bars
        return (f"<b>{title}</b><br><span style='font-size:15px;color:{INK}'>{msg}</span>"
                f"<br><span style='font-size:13px;color:{INK_2}'>{hint}</span>")

    views = [
        ("All new businesses", [True, True, False], "total", "New businesses",
         f"France starts <b>{ratio:.1f}×</b> as many businesses as Germany"),
        ("Only firms with employees", [True, False, False], "emp", "New businesses with employees",
         f"Germany <b>{k(t.loc['DE', 'emp'])}</b> · Spain {k(t.loc['ES', 'emp'])} · "
         f"France {k(t.loc['FR', 'emp'])} · Italy {k(t.loc['IT', 'emp'])}"),
        ("Per 1,000 residents", [False, False, True], "per1000",
         "New businesses with employees per 1,000 residents",
         "Germany is behind Spain and ahead of France and Italy"),
    ]
    source = layout(fig, title, "", SOURCE + " Germany's 2024 values: break in series.",
                    bottom=170, top=175)
    buttons = [dict(label=name, method="update",
                    args=[{"visible": vis},
                          {"yaxis.categoryarray": order(col), "xaxis.title.text": xtitle,
                           "title.text": heading(msg)}])
               for name, vis, col, xtitle, msg in views]

    fig.update_layout(
        barmode="stack", showlegend=True, annotations=[source],
        title_text=heading(views[0][4]),
        # legend under the chart, in its own row (only the stacked view has entries)
        legend=dict(orientation="h", x=0, xanchor="left", y=-0.24, yanchor="top"),
        updatemenus=[dict(type="buttons", direction="left", x=0, xanchor="left", y=1.02,
                          yanchor="bottom", buttons=buttons, active=0, bgcolor="white",
                          pad=dict(r=8, t=0))])
    fig.update_xaxes(title_text=views[0][3], title_standoff=8, gridcolor=GRID, zeroline=False,
                     tickformat=",", rangemode="tozero")
    fig.update_yaxes(categoryorder="array", categoryarray=order("total"), autorange="reversed",
                     showgrid=False, tickfont=dict(size=15))
    save(fig, "insight5_country_births.html")
    return t


# 2. What the business register is made of ----------------------------------------------------
def size_mix(df):
    geos = ["FR", "IT", "EU27_2020", "ES", "DE"]  # top to bottom: most one-person firms first
    sizes = ["0", "1-4", "5-9", "GE10"]
    names = [label(g) for g in geos]

    def traces(year):
        out = []
        for size in sizes:
            share, rate, flags = [], [], []
            for geo in geos:
                n, flag = value(df, geo, size, "ENT_NR", year)
                total, _ = value(df, geo, "TOTAL", "ENT_NR", year)
                r, _ = value(df, geo, size, "ENT_BRTHR_PC", year)
                share.append(n / total * 100)
                rate.append(r)
                flags.append(flag_text(flag))
            out.append(go.Bar(
                y=names, x=share, orientation="h", name=SIZE_NAMES[size],
                marker_color=SIZE_COLORS[size],
                text=[f"{s:.0f}%" if s >= 6 else "" for s in share], textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color=INK if size in ("0", "1-4") else "white", size=13),
                customdata=list(zip(rate, flags)),
                hovertemplate="<b>%{y}</b>, " + str(year) + "<br>" + SIZE_NAMES[size] +
                              ": <b>%{x:.1f}%</b> of all active businesses"
                              "<br>New businesses in this size class: %{customdata[0]:.1f} per 100"
                              "%{customdata[1]}<extra></extra>"))
        return out

    fig = go.Figure(data=traces(YEAR),
                    frames=[go.Frame(name=str(y), data=traces(y)) for y in YEARS])

    de0, _ = value(df, "DE", "0", "ENT_NR", YEAR)
    de, _ = value(df, "DE", "TOTAL", "ENT_NR", YEAR)
    eu0, _ = value(df, "EU27_2020", "0", "ENT_NR", YEAR)
    eu, _ = value(df, "EU27_2020", "TOTAL", "ENT_NR", YEAR)
    source = layout(fig, "Germany's business register has far fewer one-person firms",
                    f"Share of active businesses by number of employees. In {YEAR}: Germany "
                    f"{de0 / de * 100:.0f}%, EU-27 {eu0 / eu * 100:.0f}% one-person firms.",
                    SOURCE + " Germany's 2024 values and several 2021-2022 values: break in series.",
                    bottom=190)

    slider = dict(
        active=YEARS.index(YEAR), x=0.12, len=0.88, y=-0.17, yanchor="top", pad=dict(t=0),
        currentvalue=dict(prefix="Year: ", xanchor="right", font=dict(size=16, color=INK)),
        steps=[dict(label=str(y), method="animate",
                    args=[[str(y)], {"frame": {"duration": 600, "redraw": True},
                                     "transition": {"duration": 400}, "mode": "immediate"}])
               for y in YEARS])

    fig.update_layout(barmode="stack", annotations=[source], sliders=[slider],
                      legend=dict(orientation="h", x=0, xanchor="left", y=1.02, yanchor="bottom",
                                  traceorder="normal"))
    fig.update_xaxes(range=[0, 100], ticksuffix="%", gridcolor=GRID, zeroline=False)
    fig.update_yaxes(categoryorder="array", categoryarray=names, autorange="reversed",
                     showgrid=False, tickfont=dict(size=15))
    save(fig, "insight5_size_mix.html")


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df, pop = load()
    t = country_births(df, pop)
    print(t[["total", "solo", "emp", "per1000"]].round(2).to_string())
    size_mix(df)
