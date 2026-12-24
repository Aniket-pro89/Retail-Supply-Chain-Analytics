"""Per-session visual theme. All plot surfaces and dashboard cards share one palette."""
from html import escape

LIGHT = {
    "bg": "#F4F7FB", "surface": "#FFFFFF", "sidebar": "#E9F1F8",
    "input": "#FFFFFF", "text": "#14243D", "muted": "#4D607A",
    "border": "#CBD9E8", "grid": "#E6EDF5", "accent": "#087C88",
    "hover": "#F0F6FA", "plotly": "plotly_white",
}
DARK = {
    "bg": "#0D1525", "surface": "#17243A", "sidebar": "#111D30",
    "input": "#243650", "text": "#F0F6FF", "muted": "#C0D0E4",
    "border": "#3C5068", "grid": "#31445A", "accent": "#4CDAC9",
    "hover": "#263C55", "plotly": "plotly_dark",
}


def palette(dark: bool) -> dict:
    return DARK if dark else LIGHT


def theme_css(dark: bool) -> str:
    p = palette(dark)
    css = """
<style>
:root { color-scheme: __SCHEME__; }
html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], [data-testid="stHeader"] {
  background: __BG__ !important; color: __TEXT__ !important;
}
.stApp { --bm-text: __TEXT__; --bm-muted: __MUTED__; --bm-surface: __SURFACE__;
--bm-input: __INPUT__; --bm-border: __BORDER__; --bm-grid: __GRID__; --bm-accent: __ACCENT__; }
.block-container { padding-top: 1.35rem; padding-bottom: 3rem; max-width: 1510px; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3, [data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label { color: __TEXT__ !important; }
h1,h2,h3,h4 { letter-spacing: -0.025em; }
[data-testid="stCaptionContainer"] p { color: __MUTED__ !important; }
[data-testid="stSidebar"] {
  background: __SIDEBAR__ !important; border-right: 1px solid __BORDER__ !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] * {
  color: __TEXT__ !important;
}
div[data-testid="stMetric"] {
  background: __SURFACE__ !important; padding: 13px 16px;
  border: 1px solid __BORDER__ !important; border-top: 3px solid __ACCENT__ !important;
  border-radius: 13px; min-height: 112px;
  box-shadow: 0 5px 14px rgba(0,0,0,.06);
}
[data-testid="stMetricLabel"] *, [data-testid="stMetricLabel"] {
  color: __MUTED__ !important; font-size: .81rem !important; font-weight: 670;
}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] *,
[data-testid="stMetricValue"] > div {
  color: __TEXT__ !important; font-weight: 760 !important;
  font-size: clamp(1.18rem, 1.65vw, 1.86rem) !important;
  line-height: 1.3 !important; letter-spacing: -.022em !important;
  overflow: visible !important; text-overflow: clip !important;
  white-space: normal !important; overflow-wrap: anywhere !important;
}
[data-testid="stMetricDelta"] *, [data-testid="stMetricDelta"] {
  font-size: .81rem !important;
}
[data-testid="stVerticalBlockBorderWrapper"] > div, [data-testid="stExpander"] {
  border-color: __BORDER__ !important;
}
[data-testid="stDataFrame"] { border: 1px solid __BORDER__; border-radius: 9px; }
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-testid="stDateInput"] input,
div[data-testid="stNumberInput"] input,
input[type="text"], input[type="number"], input[type="date"] {
 background: __INPUT__ !important; color: __TEXT__ !important;
 border-color: __BORDER__ !important;
}
div[data-baseweb="select"] input,
div[data-baseweb="select"] span,
div[data-baseweb="input"] input {
 color: __TEXT__ !important;
}
div[role="listbox"], div[role="option"],
div[data-baseweb="popover"], div[data-baseweb="menu"],
div[data-baseweb="calendar"], div[data-baseweb="calendar"] * {
  background-color: __INPUT__ !important; color: __TEXT__ !important;
}
button[kind="secondary"], button[data-testid="baseButton-secondary"] {
  background: __INPUT__ !important; border-color: __BORDER__ !important;
  color: __TEXT__ !important;
}
button[kind="secondary"] *, button[data-testid="baseButton-secondary"] * {
  color: __TEXT__ !important;
}
button:focus-visible, input:focus-visible {
 outline: 2px solid __ACCENT__ !important; outline-offset: 2px;
}
section[data-testid="stSidebar"] hr, hr { border-color: __BORDER__ !important; }
.hero-panel {
  background: linear-gradient(112deg,#14243D,#205273);
  padding: 1.35rem 1.65rem; border-radius:16px;
  box-shadow:0 11px 28px rgba(0,0,0,.13); margin:0 0 .8rem;
}
.hero-panel .eyebrow { color:#99F5E5 !important; font-size:.72rem; font-weight:750;
  text-transform:uppercase; letter-spacing:.13em; }
.hero-panel .hero-title { color:#FFFFFF !important; font-size: clamp(1.4rem,2.5vw,2.3rem);
  font-weight:780; letter-spacing:-.025em; margin:.35rem 0; }
.hero-panel .hero-subtitle { color:#E1ECF7 !important; font-size:.95rem; }
.bm-panel { background:__SURFACE__;border:1px solid __BORDER__;
  color:__TEXT__; padding:14px 18px; border-radius:12px; }
.bm-panel strong { color:__TEXT__; }
.bm-panel p { color:__MUTED__; }
@media (max-width: 1150px) {
  [data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
     font-size:1.2rem !important;
  }
  div[data-testid="stMetric"] { padding:12px 10px; }
}
@media (max-width: 760px) {
  .block-container {padding-left:1rem !important;padding-right:1rem !important;}
  .hero-panel {padding:1rem;}
  div[data-testid="stMetric"] {min-height:94px;}
}
</style>
"""
    subst = {
        "__SCHEME__": "dark" if dark else "light", "__BG__": p["bg"],
        "__SURFACE__": p["surface"], "__SIDEBAR__": p["sidebar"],
        "__INPUT__": p["input"], "__TEXT__": p["text"], "__MUTED__": p["muted"],
        "__BORDER__": p["border"], "__GRID__": p["grid"], "__ACCENT__": p["accent"],
    }
    for key, val in subst.items():
        css = css.replace(key, val)
    return css


def style_figure(fig, dark: bool):
    p = palette(dark)
    fig.update_layout(
        template=p["plotly"], height=350,
        margin=dict(l=15, r=16, t=58, b=25),
        font=dict(color=p["text"], family="Arial, sans-serif"),
        title_font=dict(size=16, color=p["text"]),
        paper_bgcolor=p["surface"], plot_bgcolor=p["surface"],
        legend=dict(font=dict(color=p["muted"])),
        hoverlabel=dict(bgcolor=p["input"], font_color=p["text"]),
    )
    fig.update_xaxes(showgrid=False, linecolor=p["border"],
                     tickfont=dict(color=p["muted"]), title_font=dict(color=p["muted"]))
    fig.update_yaxes(gridcolor=p["grid"], linecolor=p["border"],
                     tickfont=dict(color=p["muted"]), title_font=dict(color=p["muted"]))
    return fig


def hero_html():
    return """<div class="hero-panel">
  <div class="eyebrow">BharatMart • Retail Intelligence Studio</div>
  <div class="hero-title">Retail Supply Chain Intelligence</div>
  <div class="hero-subtitle">Commercial performance • Fulfillment • Inventory • Customer insights</div>
</div>"""
