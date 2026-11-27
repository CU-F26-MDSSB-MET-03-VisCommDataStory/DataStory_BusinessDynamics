"""Insight 3: survival of new businesses. Interactive charts saved as HTML in figures/."""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from pitch_charts import EU27, ordinal

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

DE_COLOR = "#D1495B"
EU_COLOR = "#1D86C9"
OTHER = "#D9D4CB"
GONE = "#E3DDD2"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
GRID = "#E8E2D8"
FONT = "Inter, Segoe UI, Arial, sans-serif"
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional", "d": "definition differs"}
GAP = 12
VIEWS = [(2021, 1), (2022, 1), (2023, 1), (2021, 2), (2021, 3)]


def load():
    df = pd.read_csv(DATA_DIR / "survival.csv")
    df["flag"] = df["flag"].fillna("")
    return df


def flag_text(flag):
    return ", ".join(FLAGS[c] for c in flag if c in FLAGS)


def years_text(n):
    return f"{n} year{'s' if n > 1 else ''}"


def title(text, subtitle):
    return dict(text=f"<b>{text}</b><br><span style='font-size:14px;color:{INK_2}'>{subtitle}</span>",
                x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=21, color=INK))


def source(text, yshift):
    return dict(text=text, xref="paper", yref="paper", x=0, y=0, yshift=yshift, xanchor="left",
                yanchor="top", showarrow=False, align="left", font=dict(size=11, color=INK_2))


def dot_counts(s, year, n):
    return round(s.loc[("DE", year, n), "value"]), round(s.loc[("EU27_2020", year, n), "value"])


def dot_traces(s, year, n):
    de, eu = dot_counts(s, year, n)
    out = []
    for geo, name, color, offset, alive, other, rival in [("DE", "Germany", DE_COLOR, 0, de, eu, "the EU-27"),
                                                          ("EU27_2020", "EU-27", EU_COLOR, GAP, eu, de, "Germany")]:
        row = s.loc[(geo, year, n)]
        note = f"<br><i>Eurostat: {flag_text(row['flag'])}</i>" if row["flag"] else ""
        head = f"<b>{name}</b><br>Founded {year}, after {years_text(n)}<br>Still active: <b>{row['value']:.1f}%</b>"
        colors, lines, texts = [], [], []
        for i in range(100):
            if i < alive:
                colors.append(color); lines.append(color); texts.append(head + note)
            elif i < other:
                colors.append(BG); lines.append(color)
                texts.append(head + f"<br>Closed: one of the extra closures compared with {rival}{note}")
            else:
                colors.append(GONE); lines.append(GONE); texts.append(head + "<br>Closed" + note)
        out.append(go.Scatter(
            x=[offset + i % 10 for i in range(100)], y=[9 - i // 10 for i in range(100)],
            mode="markers", showlegend=False, hoverinfo="text", text=texts,
            marker=dict(size=19, color=colors, line=dict(color=lines, width=2.5))))
    return out


def gap_text(de, eu, exact):
    if de == eu:
        text = "Germany and the EU-27: the same number of dots"
    elif de < eu:
        text = f"Germany: <b>{eu - de} fewer</b> still active than the EU-27 (empty red circles)"
    else:
        text = f"Germany: <b>{de - eu} more</b> still active than the EU-27 (empty blue circles)"
    return text + f"<br>Exact values: Germany {exact[0]:.1f}%, EU-27 {exact[1]:.1f}%"


def dot_annotations(s, year, n):
    de, eu = dot_counts(s, year, n)
    return [
        dict(text="<b>First year</b>, by founding year:", xref="paper", yref="paper", x=0, y=1.37,
             xanchor="left", yanchor="middle", showarrow=False),
        dict(text="<b>Founded 2021</b>, after:", xref="paper", yref="paper", x=0.53, y=1.37,
             xanchor="left", yanchor="middle", showarrow=False),
        dict(text=f"Out of 100 new businesses founded in <b>{year}</b>, still active after "
                  f"<b>{years_text(n)}</b>:<br><span style='color:{DE_COLOR}'><b>Germany {de}</b></span>"
                  f"   <span style='color:{EU_COLOR}'><b>EU-27 {eu}</b></span>",
             xref="paper", yref="paper", x=0.5, y=1.03, xanchor="center", yanchor="bottom",
             showarrow=False, font=dict(size=17, color=INK)),
        dict(text="<b>Germany</b>", x=4.5, y=-1.0, showarrow=False, font=dict(size=16, color=DE_COLOR)),
        dict(text="<b>EU-27</b>", x=GAP + 4.5, y=-1.0, showarrow=False, font=dict(size=16, color=EU_COLOR)),
        dict(text=gap_text(de, eu, [s.loc[(g, year, n), "value"] for g in ["DE", "EU27_2020"]]),
             x=(GAP + 9) / 2, y=-2.2, showarrow=False,
             font=dict(size=13, color=INK)),
        source("Source: Eurostat, Business demography (bd_size), survival rate (ENT_SRVLR_BRTH_PC). "
               "Dots are rounded to whole numbers; hover for the exact value.<br>Germany's values "
               "measured in 2024 (founded 2023 after 1 year, founded 2021 after 3 years) are flagged "
               "as a break in series.", -60),
    ]


def survival_dots(df):
    s = df[df["geo"].isin(["DE", "EU27_2020"])].set_index(["geo", "birth_year", "years_survived"])
    names = {v: f"{v[0]}-{v[1]}" for v in VIEWS}
    fig = go.Figure(data=dot_traces(s, *VIEWS[0]),
                    frames=[go.Frame(name=names[v], data=dot_traces(s, *v),
                                     layout=dict(annotations=dot_annotations(s, *v))) for v in VIEWS])

    def show(views, label, duration):
        return dict(label=label, method="animate",
                    args=[[names[v] for v in views],
                          dict(mode="immediate", frame=dict(duration=duration, redraw=True),
                               transition=dict(duration=0))])

    first = [(2021, 1), (2022, 1), (2023, 1)]
    later = [(2021, 1), (2021, 2), (2021, 3)]
    menu = dict(type="buttons", direction="right", xanchor="left", y=1.37, yanchor="middle",
                bgcolor="white", showactive=False)
    fig.update_layout(
        title=title("Fewer new German businesses make it through their first year",
                    "Each dot is 1 of 100 new businesses. Grey = closed. Press Play or pick a view."),
        font=dict(family=FONT, color=INK, size=13), paper_bgcolor=BG, plot_bgcolor=BG,
        height=760, margin=dict(l=30, r=30, t=230, b=110),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
        xaxis=dict(visible=False, range=[-1, GAP + 10]),
        yaxis=dict(visible=False, range=[-2.6, 9.6], scaleanchor="x"),
        annotations=dot_annotations(s, *VIEWS[0]),
        updatemenus=[
            dict(menu, x=0.215, buttons=[show(first, "Play", 1600)]
                 + [show([v], str(v[0]), 0) for v in first]),
            dict(menu, x=0.70, buttons=[show(later, "Play", 1600)]
                 + [show([v], years_text(v[1]), 0) for v in later]),
        ],
    )
    fig.write_html(FIG_DIR / "insight3_dots.html", include_plotlyjs="directory", auto_play=False,
                   config={"displaylogo": False})


def survival_ranking(df):
    d = df[(df["time"] == 2024) & df["years_survived"].isin([1, 2, 3])]
    fig = go.Figure()
    titles = []
    for i, n in enumerate([1, 2, 3]):
        s = d[d["years_survived"] == n]
        eu = s.loc[s["geo"] == "EU27_2020", "value"].iloc[0]
        s = s[s["geo"].isin(EU27)].sort_values("value", ascending=False).reset_index(drop=True)
        rank = len(s) - s.index[s["geo"] == "DE"][0]
        titles.append(f"Germany has the {ordinal(rank)}lowest {n}-year survival rate in the EU")
        fig.add_trace(go.Bar(
            x=s["value"], y=s["geo"].map(EU27), orientation="h", visible=(i == 0), showlegend=False,
            marker_color=[DE_COLOR if g == "DE" else OTHER for g in s["geo"]],
            text=[f"{v:.1f}%" for v in s["value"]], textposition="outside",
            customdata=[[len(s) - k, len(s), flag_text(f)] for k, f in enumerate(s["flag"])],
            hovertemplate="<b>%{y}</b><br>Still active: <b>%{x:.1f}%</b><br>"
                          "Rank from lowest: %{customdata[0]} of %{customdata[1]}<br>"
                          "%{customdata[2]}<extra></extra>"))
        fig.add_trace(go.Scatter(
            x=[eu, eu], y=[s["geo"].map(EU27).iloc[0], s["geo"].map(EU27).iloc[-1]], mode="lines",
            visible=(i == 0), line=dict(color=EU_COLOR, width=2, dash="dash"), name=f"EU-27 {eu:.1f}%",
            hovertemplate=f"EU-27 overall: {eu:.1f}%<extra></extra>"))

    subtitle = "Share of enterprises still active in 2024, by years since founding"
    buttons = [dict(label=f"After {years_text(n)}", method="update",
                    args=[{"visible": [j // 2 == i for j in range(6)]},
                          {"title": title(titles[i], subtitle)}])
               for i, n in enumerate([1, 2, 3])]
    fig.update_layout(
        title=title(titles[0], subtitle),
        font=dict(family=FONT, color=INK, size=13), paper_bgcolor=BG, plot_bgcolor=BG,
        height=780, margin=dict(l=70, r=40, t=150, b=120), bargap=0.25,
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
        updatemenus=[dict(type="buttons", direction="right", x=0, xanchor="left", y=1.02,
                          yanchor="bottom", buttons=buttons, bgcolor="white")],
        legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="bottom"),
        annotations=[source("Source: Eurostat, Business demography (bd_size), ENT_SRVLR_BRTH_PC.<br>"
                            "Hover over a bar to see Eurostat flags.", -65)],
    )
    fig.update_xaxes(range=[0, 105], ticksuffix="%", gridcolor=GRID, title="% still active")
    fig.update_yaxes(showgrid=False)
    fig.write_html(FIG_DIR / "insight3_survival_ranking.html", include_plotlyjs="directory",
                   config={"displaylogo": False})


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df = load()
    pick = df[df["geo"].isin(["DE", "EU27_2020"])]
    print(pick.pivot_table(index=["geo", "birth_year"], columns="years_survived", values="value"))
    survival_dots(df)
    survival_ranking(df)
    print("Saved: figures/insight3_dots.html, figures/insight3_survival_ranking.html")
