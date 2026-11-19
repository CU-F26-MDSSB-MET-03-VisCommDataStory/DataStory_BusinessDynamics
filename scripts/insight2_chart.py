import pandas as pd
import plotly.graph_objects as go
import os

os.makedirs("figures", exist_ok=True)

# 1. Load actual datasets
kfw_path = "data/kfw_founders.csv" if os.path.exists("data/kfw_founders.csv") else "kfw_founders.csv"
bd_path = "data/birth_death_by_country.csv" if os.path.exists("data/birth_death_by_country.csv") else "birth_death_by_country.csv"

kfw = pd.read_csv(kfw_path)
bd = pd.read_csv(bd_path)

# Extract 2024 KfW numbers
all_2024 = int(kfw[(kfw["year"] == 2024) & (kfw["type"] == "All founders")]["founders"].values[0])
side_2024 = int(kfw[(kfw["year"] == 2024) & (kfw["type"] == "Side business")]["founders"].values[0])
full_2024 = all_2024 - side_2024  # Derived: All founders minus Side business

# Extract 2024 Eurostat Enterprise Births for Germany
eurostat_2024 = int(bd[(bd["geo"] == "DE") & (bd["time"] == 2024) & (bd["indic_sbs"] == "ENT_BRTH_NR")]["value"].values[0])

categories = [
    "Eurostat 2024<br>(Registered Enterprises)",
    "KfW 2024<br>(Individual Founders)"
]

fig = go.Figure()

# Trace 1: Eurostat Total Registered Enterprises
fig.add_trace(go.Bar(
    name="Eurostat: Total Enterprise Births (1 firm = 1 unit)",
    x=categories,
    y=[eurostat_2024, 0],
    marker_color="#4a7c59",
    text=[f"{eurostat_2024:,}<br>(Total Enterprises)", ""],
    textposition="inside",
    insidetextanchor="middle",
    textfont=dict(color="white", size=12.5, family="Arial"),
    hovertemplate="<b>%{x}</b><br>Unit: Legal Enterprise (e.g., 3 co-founders = 1 enterprise)<br>Count: %{y:,}<br><i>Flag: b (break in series)</i><extra></extra>"
))

# Trace 2: KfW Full-time Founders
fig.add_trace(go.Bar(
    name="KfW: Full-Time Founders (derived)",
    x=categories,
    y=[0, full_2024],
    marker_color="#1f4e78",
    text=["", f"{full_2024:,}<br>(34.7% Full-time)"],
    textposition="inside",
    insidetextanchor="middle",
    textfont=dict(color="white", size=12.5, family="Arial"),
    hovertemplate="<b>%{x}</b><br>Category: Full-Time Founders (each co-founder counted)<br>Count: %{y:,}<extra></extra>"
))

# Trace 3: KfW Side Business Founders
fig.add_trace(go.Bar(
    name="KfW: Side-Business Founders / Nebenerwerb",
    x=categories,
    y=[0, side_2024],
    marker_color="#e07a5f",
    text=["", f"{side_2024:,}<br>(65.3% Side)"],
    textposition="inside",
    insidetextanchor="middle",
    textfont=dict(color="white", size=12.5, family="Arial"),
    hovertemplate="<b>%{x}</b><br>Category: Side-Business Founders (each co-founder counted)<br>Count: %{y:,}<extra></extra>"
))

# Total labels above each bar
for x_idx, y_val, label in [
    (0, eurostat_2024, f"<b>Total: {eurostat_2024:,}</b>"),
    (1, all_2024, f"<b>Total: {all_2024:,}</b>")
]:
    fig.add_annotation(
        x=x_idx, y=y_val,
        text=label,
        showarrow=False,
        yshift=12,
        font=dict(size=13, color="#222222")
    )

fig.update_layout(
    barmode="stack",
    autosize=True,
    title=dict(
        text="<b>Side businesses drive nearly two-thirds of German start-ups</b><br>"
             "<span style='font-size:11.5px; color:#555555;'>Germany, 2024: KfW individual founders by activity type vs. Eurostat registered enterprise births</span>",
        x=0.01,
        y=0.95
    ),
    yaxis=dict(
        title="Count (Enterprises vs. Founders)",
        range=[0, 680000],
        gridcolor="#eeeeee",
        tickformat=","
    ),
    xaxis=dict(title=""),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="left",
        x=0,
        font=dict(size=10.5)
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=11),
    margin=dict(t=105, b=45, l=65, r=15),
    height=440
)

fig.write_html("figures/fig2_kfw_vs_eurostat.html", include_plotlyjs="cdn")
fig.show(config={"responsive": True, "displayModeBar": False})