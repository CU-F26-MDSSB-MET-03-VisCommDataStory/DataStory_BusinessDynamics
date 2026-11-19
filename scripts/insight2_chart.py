import plotly.graph_objects as go
import os

# Ensure the figures directory exists
os.makedirs("figures", exist_ok=True)

# 2024 Data: KfW Startup Monitor vs. Eurostat Business Demography
categories = [
    "KfW Startup Monitor<br>(All Founders Surveyed)",
    "Eurostat Official Data<br>(Registered Enterprises)"
]

full_time_or_counted = [203000, 252000]  # KfW Full-time vs. Eurostat Officially Registered
side_business_uncounted = [382000, 0]    # KfW Side Business (Nebenerwerb - mostly below EUR 22k)

fig = go.Figure()

# Layer 1: Full-time / Officially Registered Businesses
fig.add_trace(go.Bar(
    name="Full-Time / Registered (≥ EUR 22k or Staff)",
    x=categories,
    y=full_time_or_counted,
    marker_color="#1f4e78",
    text=["203k<br>(34.7% Full-time)", "252k<br>(100% Counted)"],
    textposition="inside",
    insidetextanchor="middle",
    textfont=dict(color="white", size=12, family="Arial"),
    hovertemplate="<b>%{x}</b><br>Category: Full-Time / Registered<br>Count: %{y:,}<extra></extra>"
))

# Layer 2: Side Businesses (Mostly excluded from Eurostat due to the EUR 22k revenue rule)
fig.add_trace(go.Bar(
    name="Side Businesses / Nebenerwerb (< EUR 22k)",
    x=categories,
    y=side_business_uncounted,
    marker_color="#e07a5f",
    text=["382k<br>(65.3% Side Business)", ""],
    textposition="inside",
    insidetextanchor="middle",
    textfont=dict(color="white", size=12, family="Arial"),
    hovertemplate="<b>%{x}</b><br>Category: Side Business (Nebenerwerb)<br>Count: %{y:,}<br><i>Excluded from Eurostat if revenue < EUR 22,000/yr</i><extra></extra>"
))

# Total annotations above each bar
fig.add_annotation(
    x=0, y=585000,
    text="<b>Total: 585,000</b>",
    showarrow=False,
    yshift=12,
    font=dict(size=13, color="#1f4e78")
)

fig.add_annotation(
    x=1, y=252000,
    text="<b>Total: 252,000</b>",
    showarrow=False,
    yshift=12,
    font=dict(size=13, color="#1f4e78")
)

# Callout box placed cleanly in the empty space above the Eurostat bar
fig.add_annotation(
    x=0.36, y=420000,
    ax=1.0, ay=420000,
    xref="x", yref="y", axref="x", ayref="y",
    text="<b>~333k Missing Start-ups</b><br>Side ventures (< EUR 22k/yr)<br>aren't counted by Eurostat",
    showarrow=True,
    arrowhead=2,
    arrowsize=1,
    arrowwidth=1.5,
    arrowcolor="#d9534f",
    bgcolor="#fff5f5",
    bordercolor="#e07a5f",
    borderwidth=1,
    borderpad=5,
    font=dict(size=11, color="#333333")
)

# Configure responsive layout and styling (no horizontal scrollbar or clipping)
fig.update_layout(
    barmode="stack",
    autosize=True,
    title=dict(
        text="<b>Germany isn't starting less - it's counting less (2024)</b><br>"
             "<span style='font-size:12px; color:#555555;'>KfW Startup Monitor vs. Eurostat Enterprise Births & the EUR 22,000 Threshold Rule</span>",
        x=0.01,
        y=0.95
    ),
    yaxis=dict(
        title="New Ventures / Founders",
        range=[0, 670000],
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
        font=dict(size=11)
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=11),
    margin=dict(t=95, b=45, l=65, r=15),
    height=440
)

# Save as standalone HTML
fig.write_html("figures/fig2_kfw_vs_eurostat.html", include_plotlyjs="cdn")

# Render interactive figure in Quarto responsively
fig.show(config={"responsive": True, "displayModeBar": False})