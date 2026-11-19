"""Insight 4: interactive and animated sector charts (plotly). Saved as HTML in figures/.

1. insight4_sector_race.html      animated bars: birth rate by sector, Germany vs EU-27, 2021-2024
2. insight4_sector_bubbles.html   animated bubbles: birth rate vs death rate per sector, Germany
   insight4_sector_bubbles_eu.html  the same for the EU-27
3. insight4_sector_explorer.html  pick a sector from a menu and see its trend 2021-2024
"""

import math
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


def save(fig, name, autoplay=False, size=("100%", "100%")):
    # by default the chart fills its iframe, so the same file fits the report and the slides
    fig.write_html(FIG_DIR / name, include_plotlyjs="directory", auto_play=False,
                   default_width=size[0], default_height=size[1],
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
# Label placement for the bubble chart. The chart has a fixed size (REF), so the
# labels can be placed in pixels and never overlap, in the report or on a slide.
REF = dict(width=820, height=660, l=70, r=215, t=105, b=200)
MAIN = {"C", "Q", "D", "R"}          # sectors the text talks about: shown in bold
LIM = 18.5
MAX_BUBBLE = 38                      # diameter in px of the biggest bubble


def text_box(label, bold):
    w = len(label) * (7.4 if bold else 6.3) + 6
    return w, 16


def place_labels(points):
    """points: list of dicts with code, x, y, r (radius px). Returns {code: (ax, ay)}."""
    pw = REF["width"] - REF["l"] - REF["r"]
    ph = REF["height"] - REF["t"] - REF["b"]
    sx, sy = pw / LIM, ph / LIM
    for p in points:
        p["px"] = REF["l"] + p["x"] * sx
        p["py"] = REF["t"] + (LIM - p["y"]) * sy
    # areas to keep free: the "Shrinking" and "Growing" notes
    boxes = [(REF["l"] + 50, REF["t"], REF["l"] + 230, REF["t"] + 36),
             (REF["l"] + pw - 190, REF["t"] + ph - 40, REF["l"] + pw, REF["t"] + ph)]

    def hits_box(b):
        return any(not (b[2] < o[0] or b[0] > o[2] or b[3] < o[1] or b[1] > o[3]) for o in boxes)

    def hits_bubble(b, skip=None):
        for q in points:
            if q is skip:
                continue
            cx = min(max(q["px"], b[0]), b[2])
            cy = min(max(q["py"], b[1]), b[3])
            if (cx - q["px"]) ** 2 + (cy - q["py"]) ** 2 < (q["r"] + 2) ** 2:
                return True
        return False

    def line_hits(p, tx, ty):
        # leader line from bubble edge to label must not cross other labels
        for t in [i / 10 for i in range(2, 10)]:
            x, y = p["px"] + (tx - p["px"]) * t, p["py"] + (ty - p["py"]) * t
            if any(o[0] < x < o[2] and o[1] < y < o[3] for o in boxes):
                return True
        return False

    def overlap(b1, b2):
        w = min(b1[2], b2[2]) - max(b1[0], b2[0])
        h = min(b1[3], b2[3]) - max(b1[1], b2[1])
        return max(0, w) * max(0, h)

    def bubble_overlap(b):
        total = 0
        for q in points:
            cx = min(max(q["px"], b[0]), b[2])
            cy = min(max(q["py"], b[1]), b[3])
            d = math.hypot(cx - q["px"], cy - q["py"])
            total += max(0, q["r"] + 3 - d)
        return total

    def crossings(p, tx, ty):
        n = 0
        for t in [i / 12 for i in range(2, 11)]:
            x, y = p["px"] + (tx - p["px"]) * t, p["py"] + (ty - p["py"]) * t
            n += sum(o[0] < x < o[2] and o[1] < y < o[3] for o in boxes)
        return n

    out = {}
    order = sorted(points, key=lambda p: (p["code"] not in MAIN, -p["r"]))
    angles = list(range(0, 360, 15))
    for p in order:
        w, h = text_box(SHORT[p["code"]], p["code"] in MAIN)
        best, best_score = None, float("inf")
        for dist in [3, 10, 18, 28, 40, 54, 70, 88, 108, 130, 155, 185, 220]:
            for a in angles:
                rad = math.radians(a)
                dx, dy = math.cos(rad), -math.sin(rad)
                reach = p["r"] + dist
                cx = p["px"] + dx * (reach + w / 2 * abs(dx))
                cy = p["py"] + dy * (reach + h / 2 * abs(dy))
                b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                if b[0] < REF["l"] + 2 or b[2] > REF["l"] + pw - 2 or b[1] < REF["t"] or b[3] > REF["t"] + ph:
                    continue
                score = (sum(overlap(b, o) for o in boxes) * 50 + bubble_overlap(b) * 400
                         + crossings(p, cx, cy) * 300 + dist * 1.0
                         + (0 if a in (0, 180) else 4))  # slight preference for left/right
                if score < best_score:
                    best, best_score = (cx, cy, b), score
            if best_score < 1e6 and best_score <= dist + 4:  # clean spot found at this distance
                break
        boxes.append(best[2])
        out[p["code"]] = (best[0] - p["px"], best[1] - p["py"])
    return out


def bubble_annotations(s, max_n):
    """Static notes plus one label (with a thin leader line) per sector.

    Plotly updates annotations by position when it animates, so every frame must have
    the same annotations in the same order with all settings given. Sectors without
    data get an invisible placeholder."""
    notes = [
        dict(x=2.2, y=17.6, xref="x", yref="y", text="<b>Shrinking</b><br>more closed than opened",
             showarrow=False, font=dict(color=DE_COLOR, size=13), align="left", xanchor="left",
             yanchor="top", visible=True),
        dict(x=17.9, y=0.4, xref="x", yref="y", text="<b>Growing</b><br>more opened than closed",
             showarrow=False, font=dict(color="#3C8D7A", size=13), align="right", xanchor="right",
             yanchor="bottom", visible=True),
    ]
    known = s.dropna(subset=["ENT_BRTHR_PC", "ENT_DTHR_PC"])
    pts = [dict(code=c, x=row["ENT_BRTHR_PC"], y=row["ENT_DTHR_PC"],
                r=max(4, MAX_BUBBLE / 2 * math.sqrt(row["ENT_NR"] / max_n)))
           for c, row in known.iterrows()]
    offsets = place_labels(pts)
    by_code = {p["code"]: p for p in pts}
    labels = []
    for code in SHORT:  # fixed order
        if code not in by_code:
            labels.append(dict(x=0, y=0, xref="x", yref="y", ax=0, ay=0, axref="pixel",
                               ayref="pixel", text=" ", showarrow=False, visible=False))
            continue
        p = by_code[code]
        ax, ay = offsets[code]
        main = code in MAIN
        far = math.hypot(ax, ay) > p["r"] + 30
        labels.append(dict(
            x=p["x"], y=p["y"], xref="x", yref="y", ax=ax, ay=ay, axref="pixel", ayref="pixel",
            text=f"<b>{SHORT[code]}</b>" if main else SHORT[code],
            font=dict(size=12 if main else 10.5, color=INK if main else INK_2),
            showarrow=True, arrowhead=0, arrowwidth=0.8,
            arrowcolor="rgba(91,100,112,0.55)" if far else "rgba(0,0,0,0)",
            standoff=p["r"], xanchor="center", yanchor="middle", visible=True))
    return notes, labels


def sector_bubbles(df, geo, filename, title):
    name = GEO[geo]
    de = df[df["geo"] == geo]
    piv = de.pivot_table(index=["time", "nace_r2"], columns="indic_sbs", values="value")
    flags = de.pivot_table(index=["time", "nace_r2"], columns="indic_sbs", values="flag",
                           aggfunc="first")
    max_n = piv["ENT_NR"].max()

    def frame(year):
        traces = []
        s_all = piv.loc[year]
        for group, (codes, color) in GROUPS.items():
            s = s_all.reindex(codes)
            net = s["ENT_BRTHR_PC"] - s["ENT_DTHR_PC"]
            fl = flags.loc[year].reindex(codes)["ENT_DTHR_PC"].fillna("")
            # sectors without data are put outside the visible area (not left empty),
            # because empty points can leave a ghost bubble behind when plotly animates
            missing = s["ENT_BRTHR_PC"].isna() | s["ENT_DTHR_PC"].isna()
            xs = s["ENT_BRTHR_PC"].where(~missing, -50)
            ys = s["ENT_DTHR_PC"].where(~missing, -50)
            traces.append(go.Scatter(
                x=xs, y=ys, mode="markers", name=group, cliponaxis=True,
                hovertext=[SHORT[c] for c in codes],
                marker=dict(size=[max(8, MAX_BUBBLE * math.sqrt(n / max_n)) if n == n else 8
                                  for n in s["ENT_NR"]],
                            color=color, opacity=0.8, line=dict(color="white", width=1.5)),
                customdata=np.stack([s["ENT_NR"], net, [flag_text(f) for f in fl]], axis=-1),
                hovertemplate=f"<b>%{{hovertext}}</b> ({name}, {year})"
                              "<br>Opened: <b>%{x:.1f}%</b>   Closed: <b>%{y:.1f}%</b>"
                              "<br>Net change: <b>%{customdata[1]:+.1f} points</b>"
                              "<br>Active businesses: %{customdata[0]:,.0f}"
                              "<br>%{customdata[2]}<extra></extra>"))
        known = s_all.dropna(subset=["ENT_BRTHR_PC", "ENT_DTHR_PC"])
        growing = int((known["ENT_BRTHR_PC"] > known["ENT_DTHR_PC"]).sum())
        return traces, bubble_annotations(s_all, max_n), (growing, len(known))

    parts = {}
    for y in YEARS:
        tr, (notes, labels), growing = frame(y)
        count = dict(text=f"<b>{y}</b>: {growing[0]} of {growing[1]} sectors growing",
                     xref="paper", yref="paper", x=1.02, y=0.05, xanchor="left", yanchor="middle",
                     showarrow=False, font=dict(size=14, color=INK), visible=True)
        parts[y] = (tr, notes + [count], labels)
    fig = go.Figure(data=parts[YEARS[0]][0])

    fig.add_shape(type="path", path=f"M 0 0 L {LIM} {LIM} L 0 {LIM} Z",
                  fillcolor="rgba(209,73,91,0.07)", line_width=0, layer="below")
    fig.add_shape(type="line", x0=0, y0=0, x1=LIM, y1=LIM,
                  line=dict(color=INK_2, width=1.3, dash="dot"), layer="below")
    play = dict(PLAY_BUTTONS, y=-0.2)
    slider = dict(year_slider(), y=-0.2)
    fig.update_layout(
        updatemenus=[play], sliders=[slider],
        legend=dict(orientation="v", x=1.02, xanchor="left", y=1, yanchor="top",
                    title_text="Sector group", itemsizing="constant", itemclick=False,
                    itemdoubleclick=False),
    )
    fig.update_xaxes(range=[0, LIM], ticksuffix="%", gridcolor=GRID, zeroline=False,
                     title="Opened: birth rate (% of active businesses)")
    fig.update_yaxes(range=[0, LIM], ticksuffix="%", gridcolor=GRID, zeroline=False,
                     tickvals=list(range(2, 19, 2)), ticktext=[f"{v}%" for v in range(2, 19, 2)],
                     title="Closed: death rate (% of active businesses)")
    note = ("and Germany's 2023-2024 values<br>are flagged as a break in series, "
            "so part of the 2024 jump may come from changes in how the data was collected."
            if geo == "DE" else
            "and 2021 death rates are partly estimated.<br>"
            "EU-27 birth rates for Mining and Water & waste are missing for 2021.")
    layout(fig, title,
           f"Each bubble is a sector. Bubble size = number of active businesses. {name}, 2021-2024.",
           "Source: Eurostat, Business demography (bd_size). Death rates for 2024 are provisional, "
           + note, 0)
    # the layout() helper adds the source note; put it in every frame at the same place
    source = fig.layout.annotations[-1].to_plotly_json()
    source.update(yshift=-165, xref="paper", yref="paper", visible=True)
    frames = []
    for y in YEARS:
        tr, fixed, labels = parts[y]
        frames.append(go.Frame(data=tr, name=str(y),
                               layout=dict(annotations=fixed + [source] + labels)))
    fig.frames = frames
    fig.layout.annotations = frames[0].layout.annotations
    fig.update_layout(margin=dict(l=REF["l"], r=REF["r"], t=REF["t"], b=REF["b"]))
    fig.update_layout(title=dict(y=0.98), autosize=False, width=REF["width"], height=REF["height"])
    save(fig, filename, autoplay=True,
         size=(f"{REF['width']}px", f"{REF['height']}px"))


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
    sector_bubbles(df, "DE", "insight4_sector_bubbles.html",
                   "In 2024, every German sector moved into the shrinking zone")
    sector_bubbles(df, "EU27_2020", "insight4_sector_bubbles_eu.html",
                   "In the EU-27, most sectors were still growing in 2024")
    sector_explorer(df)
    print("Saved: figures/insight4_sector_race.html, figures/insight4_sector_bubbles.html, "
          "figures/insight4_sector_bubbles_eu.html, figures/insight4_sector_explorer.html")
