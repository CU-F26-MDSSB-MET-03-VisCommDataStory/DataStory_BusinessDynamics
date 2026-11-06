"""Insight 3: interactive survival charts (plotly). Saved as HTML in figures/."""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from pitch_charts import EU27, ordinal

DATA_DIR = Path("data")
FIG_DIR = Path("figures")

DE_COLOR = "#D1495B"
EU_COLOR = "#1D86C9"
OTHER = "#D9D4CB"
BG = "#FBF8F3"
INK = "#1B2A3A"
INK_2 = "#5B6470"
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional", "d": "definition differs"}


def flag_text(flag):
    return ", ".join(FLAGS[c] for c in flag if c in FLAGS)


def layout(fig, title, subtitle, source, height):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b><br><span style='font-size:14px;color:{INK_2}'>{subtitle}</span>",
                   x=0.02, xanchor="left", y=0.96, yanchor="top", font=dict(size=22, color=INK)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK, size=13),
        paper_bgcolor=BG, plot_bgcolor=BG, height=height,
        margin=dict(l=70, r=40, t=150, b=120),
        hoverlabel=dict(bgcolor="white", font=dict(size=13, color=INK), bordercolor="#CCCCCC"),
    )
    fig.add_annotation(text=source, xref="paper", yref="paper", x=0, y=0, yanchor="top", yshift=-65,
                       showarrow=False, xanchor="left", font=dict(size=11, color=INK_2), align="left")


def survival_trend(df):
    d = df[df["geo"].isin(["DE", "EU27_2020"]) & df["birth_year"].between(2021, 2023)]
    fig = go.Figure()
    views = [("Y1", "1 year"), ("Y2", "2 years")]
    for i, (age, label) in enumerate(views):
        for geo, name, color in [("EU27_2020", "EU-27", EU_COLOR), ("DE", "Germany", DE_COLOR)]:
            s = d[(d["geo"] == geo) & (d["age"] == age)].sort_values("birth_year")
            fig.add_trace(go.Scatter(
                x=s["birth_year"], y=s["value"], name=name, visible=(i == 0),
                mode="lines+markers+text", text=[f"{v:.1f}%" for v in s["value"]],
                textposition="top center" if geo == "EU27_2020" else "bottom center",
                textfont=dict(color=color, size=13),
                line=dict(color=color, width=4), marker=dict(size=11, color=color),
                customdata=[flag_text(f) for f in s["flag"]],
                hovertemplate=f"<b>{name}</b><br>Founded in %{{x}}<br>"
                              f"Still active after {label}: <b>%{{y:.1f}}%</b><br>%{{customdata}}<extra></extra>"))

    ranges = []
    for age, _ in views:
        v = d.loc[d["age"] == age, "value"]
        ranges.append([v.min() - 1.5, v.max() + 1.5])
    buttons = [dict(label=f"After {label}", method="update",
                    args=[{"visible": [j // 2 == i for j in range(4)]}, {"yaxis.range": ranges[i]}])
               for i, (_, label) in enumerate(views)]
    fig.update_layout(updatemenus=[dict(type="buttons", direction="right", x=0, xanchor="left",
                                        y=1.02, yanchor="bottom", buttons=buttons, bgcolor="white")],
                      legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="bottom"))
    fig.update_xaxes(tickvals=[2021, 2022, 2023], title="Year the businesses were founded",
                     showgrid=False, range=[2020.7, 2023.3])
    fig.update_yaxes(title="% still active", ticksuffix="%", gridcolor="#E8E2D8", zeroline=False,
                     range=ranges[0])
    layout(fig, "New German businesses survive less often than before",
           "Share of new enterprises still active after 1 or 2 years, by founding year",
           "Source: Eurostat, Business demography (bd_size), ENT_SRVLR_BRTH_PC.<br>"
           "Germany's 2024 values are flagged as a break in series. Y-axis does not start at 0.", 560)
    fig.write_html(FIG_DIR / "insight3_survival_trend.html", include_plotlyjs="directory")


def survival_ranking(df):
    d = df[(df["time"] == 2024) & df["age"].isin(["Y1", "Y2", "Y3"])]
    fig = go.Figure()
    views, titles = ["Y1", "Y2", "Y3"], []
    for i, age in enumerate(views):
        s = d[d["age"] == age]
        eu = s.loc[s["geo"] == "EU27_2020", "value"].iloc[0]
        s = s[s["geo"].isin(EU27)].sort_values("value", ascending=False).reset_index(drop=True)
        rank = len(s) - s.index[s["geo"] == "DE"][0]
        years = int(age[1])
        titles.append(f"Germany has the {ordinal(rank)}lowest {years}-year survival rate in the EU")
        fig.add_trace(go.Bar(
            x=s["value"], y=s["geo"].map(EU27), orientation="h", visible=(i == 0), showlegend=False,
            marker_color=[DE_COLOR if g == "DE" else OTHER for g in s["geo"]],
            text=[f"{v:.1f}%" for v in s["value"]], textposition="outside",
            customdata=[[len(s) - k, len(s), flag_text(f)] for k, f in enumerate(s["flag"])],
            hovertemplate="<b>%{y}</b><br>Still active: <b>%{x:.1f}%</b><br>"
                          "Rank from lowest: %{customdata[0]} of %{customdata[1]}<br>%{customdata[2]}<extra></extra>"))
        fig.add_trace(go.Scatter(
            x=[eu, eu], y=[s["geo"].map(EU27).iloc[0], s["geo"].map(EU27).iloc[-1]],
            mode="lines", visible=(i == 0), line=dict(color=EU_COLOR, width=2, dash="dash"),
            name=f"EU-27 {eu:.1f}%", hovertemplate=f"EU-27 overall: {eu:.1f}%<extra></extra>"))

    buttons = [dict(label=f"After {int(a[1])} year{'s' if a != 'Y1' else ''}", method="update",
                    args=[{"visible": [j // 2 == i for j in range(6)]},
                          {"title.text": f"<b>{titles[i]}</b><br><span style='font-size:14px;color:{INK_2}'>"
                                         f"Share of enterprises still active in 2024, by years since founding</span>"}])
               for i, a in enumerate(views)]
    fig.update_layout(updatemenus=[dict(type="buttons", direction="right", x=0, xanchor="left",
                                        y=1.02, yanchor="bottom", buttons=buttons, bgcolor="white")],
                      showlegend=True, legend=dict(orientation="h", x=1, xanchor="right", y=1.02,
                                                   yanchor="bottom"),
                      bargap=0.25)
    fig.update_xaxes(range=[0, 105], ticksuffix="%", gridcolor="#E8E2D8", title="% still active")
    fig.update_yaxes(showgrid=False)
    layout(fig, titles[0], "Share of enterprises still active in 2024, by years since founding",
           "Source: Eurostat, Business demography (bd_size), ENT_SRVLR_BRTH_PC.<br>"
           "Hover over a bar to see Eurostat flags.", 780)
    fig.write_html(FIG_DIR / "insight3_survival_ranking.html", include_plotlyjs="directory")


if __name__ == "__main__":
    FIG_DIR.mkdir(exist_ok=True)
    df = pd.read_csv(DATA_DIR / "survival.csv")
    df["flag"] = df["flag"].fillna("")
    survival_trend(df)
    survival_ranking(df)
    print("Saved: figures/insight3_survival_trend.html, figures/insight3_survival_ranking.html")
