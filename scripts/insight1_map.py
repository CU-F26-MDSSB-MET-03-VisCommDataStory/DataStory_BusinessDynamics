"""Insight 1: interactive map of enterprise birth rates, EU-27 countries, 2021-2024."""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from pitch_charts import EU27, ordinal

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

DE_COLOR = "#D1495B"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
YEARS = [2021, 2022, 2023, 2024]
ISO3 = {
    "BE": "BEL", "BG": "BGR", "CZ": "CZE", "DK": "DNK", "DE": "DEU", "EE": "EST", "IE": "IRL",
    "EL": "GRC", "ES": "ESP", "FR": "FRA", "HR": "HRV", "IT": "ITA", "CY": "CYP", "LV": "LVA",
    "LT": "LTU", "LU": "LUX", "HU": "HUN", "MT": "MLT", "NL": "NLD", "AT": "AUT", "PL": "POL",
    "PT": "PRT", "RO": "ROU", "SI": "SVN", "SK": "SVK", "FI": "FIN", "SE": "SWE",
}
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional"}


def load():
    df = pd.read_csv(DATA_DIR / "birth_death_by_country.csv")
    df = df[(df["indic_sbs"] == "ENT_BRTHR_PC") & df["time"].isin(YEARS)
            & df["geo"].isin(list(EU27) + ["EU27_2020"])].copy()
    df["flag"] = df["flag"].fillna("")
    return df


def year_data(df, year):
    d = df[(df["time"] == year) & (df["geo"] != "EU27_2020")].copy()
    d["rank"] = d["value"].rank(method="min").astype(int)
    d["iso3"] = d["geo"].map(ISO3)
    d["name"] = d["geo"].map(EU27)
    eu = df.loc[(df["time"] == year) & (df["geo"] == "EU27_2020"), "value"].iloc[0]
    d["hover"] = [
        f"<b>{n}</b><br>New businesses: <b>{v:.1f}%</b> of all businesses<br>"
        f"EU-27 overall: {eu:.1f}%<br>Rank from lowest: {r} of {len(d)}"
        + (f"<br><i>{', '.join(FLAGS[c] for c in f if c in FLAGS)}</i>" if f else "")
        for n, v, r, f in zip(d["name"], d["value"], d["rank"], d["flag"])]
    return d, eu


def traces(df, year):
    d, _ = year_data(df, year)
    de = d[d["geo"] == "DE"]
    return [
        go.Choropleth(locations=d["iso3"], z=d["value"], text=d["hover"], hoverinfo="text",
                      zmin=4, zmax=18, colorscale=[[0, "#F2E9DC"], [0.5, "#7FB3C8"], [1, "#1D4E6E"]],
                      marker_line_color="white", marker_line_width=0.6,
                      colorbar=dict(title="New businesses<br>as % of all", ticksuffix="%", len=0.6,
                                    thickness=14, x=0.98)),
        go.Choropleth(locations=de["iso3"], z=[1], text=de["hover"], hoverinfo="text",
                      colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]], showscale=False,
                      marker_line_color=DE_COLOR, marker_line_width=3.5),
    ]


def headline(df, year):
    d, eu = year_data(df, year)
    de = d[d["geo"] == "DE"].iloc[0]
    return (f"<b>{year}</b>: Germany {de['value']:.1f}% vs EU-27 {eu:.1f}%. "
            f"Germany is the <b>{ordinal(de['rank'])}lowest</b> of 27.")


def note(df, year):
    return [dict(text=headline(df, year), xref="paper", yref="paper", x=0, y=1.0, xanchor="left",
                 yanchor="bottom", showarrow=False, font=dict(size=16, color=INK)),
            dict(text="Source: Eurostat, Business demography (bd_size), enterprise birth rate. "
                      "Hover over a country for details.<br>Germany's 2024 value is flagged as a "
                      "break in series.",
                 xref="paper", yref="paper", x=0, y=0, yshift=-85, xanchor="left", yanchor="top",
                 showarrow=False, align="left", font=dict(size=11, color=INK_2))]


def build(df):
    fig = go.Figure(data=traces(df, YEARS[-1]),
                    frames=[go.Frame(name=str(y), data=traces(df, y), layout=dict(annotations=note(df, y)))
                            for y in YEARS])
    fig.update_geos(scope="europe", projection_type="azimuthal equal area", resolution=50,
                    projection_rotation=dict(lon=15, lat=52), center=dict(lon=15, lat=53), projection_scale=1.25,
                    showcountries=True, countrycolor="#E3DDD2", showland=True, landcolor="#ECE8E1",
                    showocean=False, showlakes=False, showframe=False, bgcolor=BG)
    steps = [dict(label=str(y), method="animate",
                  args=[[str(y)], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                       transition=dict(duration=0))]) for y in YEARS]
    fig.update_layout(
        title=dict(text="<b>The EU's biggest economy starts fewer businesses than most of the EU</b><br>"
                        f"<span style='font-size:14px;color:{INK_2}'>New businesses as % of all active "
                        "businesses, EU-27 countries. Darker = more new businesses.</span>",
                   x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=21, color=INK)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=13),
        paper_bgcolor=BG, height=760, margin=dict(l=10, r=10, t=110, b=145),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
        annotations=note(df, YEARS[-1]),
        sliders=[dict(active=len(YEARS) - 1, steps=steps, x=0.12, len=0.86, y=-0.03, yanchor="top",
                      currentvalue=dict(visible=False), pad=dict(t=0))],
        updatemenus=[dict(type="buttons", x=0, xanchor="left", y=-0.03, yanchor="top", bgcolor="white",
                          buttons=[dict(label="Play", method="animate",
                                        args=[None, dict(frame=dict(duration=1200, redraw=True),
                                                         fromcurrent=False)])])],
    )
    return fig


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    topo = (DATA_DIR / "europe_50m.json").read_text()
    (FIG_DIR / "europe_50m.js").write_text(f"window.PlotlyGeoAssets = {{topojson: {{europe_50m: {topo}}}}};")
    html = build(load()).to_html(include_plotlyjs="directory", auto_play=False, config={"displaylogo": False})
    html = html.replace('<script charset="utf-8" src="plotly.min.js">',
                        '<script src="europe_50m.js"></script><script charset="utf-8" src="plotly.min.js">', 1)
    (FIG_DIR / "insight1_map.html").write_text(html)
    print("Saved figures/insight1_map.html and figures/europe_50m.js")
