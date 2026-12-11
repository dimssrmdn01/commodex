"""Tema dan CSS untuk dashboard Commodex: aurora glass di atas navy."""

import streamlit as st

THEME = {
    "bg": "#0a0f1d",
    "panel": "#121a2b",
    "panel2": "#18233a",
    "border": "rgba(255,255,255,0.09)",
    "text": "#F4F1EA",
    "muted": "#9AA6BC",
    "bronze": "#E9AE74",
    "silver": "#DDE3EC",
    "gold": "#FFD866",
    "up": "#3DDC97",
    "down": "#FF6B6B",
}

_FONTS = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Sora:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');"
)

_CSS = """
html, body, [class*="css"] { font-family: 'Sora', sans-serif; }

/* ---------- latar aurora ---------- */
.stApp {
    color: var(--text);
    background:
        radial-gradient(900px 640px at 10% 4%,   rgba(255,190,70,0.42), transparent 65%),
        radial-gradient(1000px 700px at 92% 2%,  rgba(70,130,255,0.46), transparent 65%),
        radial-gradient(800px 640px at 2% 64%,   rgba(40,205,185,0.34), transparent 65%),
        radial-gradient(1000px 720px at 98% 72%, rgba(160,120,250,0.42), transparent 65%),
        radial-gradient(900px 600px at 50% 112%, rgba(250,100,130,0.28), transparent 65%),
        linear-gradient(180deg, #121c33 0%, #0c1324 100%);
    background-attachment: fixed;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppViewContainer"]::after {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background: radial-gradient(rgba(255,255,255,0.07) 1px, transparent 1px) 0 0 / 30px 30px;
    -webkit-mask-image: radial-gradient(ellipse at 50% 30%, #000 0%, transparent 75%);
    mask-image: radial-gradient(ellipse at 50% 30%, #000 0%, transparent 75%);
}
@keyframes drift {
    0%   { transform: translate3d(0, 0, 0) scale(1); }
    50%  { transform: translate3d(2%, -2%, 0) scale(1.06); }
    100% { transform: translate3d(-2%, 2%, 0) scale(1.02); }
}
@media (prefers-reduced-motion: reduce) {
    [data-testid="stAppViewContainer"]::before { animation: none; }
}

#MainMenu, footer, .stDeployButton { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { position: relative; z-index: 1; padding-top: 2.4rem; padding-bottom: 4rem; max-width: 1240px; }

::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.14); border-radius: 10px; }
::-webkit-scrollbar-track { background: transparent; }

/* ---------- hero ---------- */
.eyebrow {
    display: inline-flex; align-items: center; gap: 8px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.68rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: var(--gold); margin-bottom: 0.7rem;
}
.eyebrow::before { content: ""; width: 26px; height: 1px; background: linear-gradient(90deg, transparent, var(--gold)); }
.hero-title { font-size: 3.6rem !important; font-weight: 700; letter-spacing: -2px; line-height: 1.02; margin: 0; display: flex; align-items: center; }
.hero-text {
    background: linear-gradient(95deg, #FFFFFF 0%, #FFE9A8 45%, #FFB84D 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero-sub { color: var(--muted); font-size: 1rem; max-width: 720px; line-height: 1.6; margin: 0.7rem 0 1.2rem 0; }
.medals { display: inline-flex; gap: 7px; margin-right: 18px; }
.medal { width: 15px; height: 15px; border-radius: 50%; display: inline-block; box-shadow: 0 0 16px rgba(255,255,255,0.18), inset 0 -2px 3px rgba(0,0,0,0.25); }
.pill {
    display: inline-flex; align-items: center; gap: 9px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: var(--silver);
    background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12);
    border-radius: 999px; padding: 7px 16px; margin-bottom: 1.8rem;
    -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
}
.dot { width: 7px; height: 7px; border-radius: 50%; background: var(--up); box-shadow: 0 0 10px var(--up); animation: pulse 2.4s infinite; }
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: .3; } }

/* ---------- kaca: kartu KPI & ticker ---------- */
div[data-testid="stMetric"], .tcard {
    position: relative;
    background: linear-gradient(155deg, rgba(255,255,255,0.09) 0%, rgba(255,255,255,0.03) 55%, rgba(255,255,255,0.05) 100%);
    -webkit-backdrop-filter: blur(18px) saturate(140%); backdrop-filter: blur(18px) saturate(140%);
    border-radius: 18px;
    box-shadow: 0 10px 34px rgba(3,8,20,0.35), inset 0 1px 0 rgba(255,255,255,0.08);
    transition: transform .25s ease, box-shadow .25s ease;
}
div[data-testid="stMetric"]::before, .tcard::before {
    content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1px; pointer-events: none;
    background: linear-gradient(140deg, rgba(255,255,255,0.28), rgba(255,255,255,0.05) 40%, rgba(255,216,102,0.28));
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude;
}
div[data-testid="stMetric"] { padding: 1.15rem 1.35rem; }
div[data-testid="stMetric"]:hover, .tcard:hover { transform: translateY(-4px); box-shadow: 0 18px 44px rgba(3,8,20,0.45), 0 0 40px rgba(255,216,102,0.06); }
div[data-testid="stMetricLabel"], div[data-testid="stMetric"] label {
    color: var(--muted) !important; font-size: 0.68rem !important;
    text-transform: uppercase; letter-spacing: 0.12em; font-weight: 500;
}
div[data-testid="stMetricValue"] { font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 1.6rem; letter-spacing: -0.5px; }
div[data-testid="stMetricValue"] > div { overflow: visible !important; text-overflow: clip !important; white-space: nowrap; }
div[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; }

/* ---------- ticker ---------- */
.ticker { display: grid; grid-template-columns: repeat(auto-fit, minmax(176px, 1fr)); gap: 14px; margin: 0.2rem 0 1.6rem 0; }
.tcard { padding: 14px 16px 10px 16px; overflow: hidden; min-height: 150px; display: flex; flex-direction: column; justify-content: space-between; }
.tcard.active { box-shadow: 0 14px 40px rgba(255,200,87,0.14), 0 0 0 1px rgba(255,216,102,0.35), inset 0 1px 0 rgba(255,255,255,0.12); }
.tcard.active::before { background: linear-gradient(140deg, #FFD866, rgba(255,216,102,0.15) 45%, #FFB84D); }
.tname { color: var(--muted); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.12em; font-weight: 500; }
.tprice { font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 1.1rem; margin: 5px 0 6px 0; white-space: nowrap; letter-spacing: -0.3px; }
.tchg { display: inline-flex; align-self: flex-start; align-items: center; gap: 4px; font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; font-weight: 500; padding: 2px 8px; border-radius: 999px; }
.tchg.up { color: var(--up); background: rgba(61,220,151,0.12); }
.tchg.down { color: var(--down); background: rgba(255,107,107,0.12); }
.tcard svg { width: 100%; height: 36px; margin-top: 8px; display: block; }

/* ---------- tab ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.10);
    border-radius: 14px; padding: 5px; width: fit-content; margin-bottom: 1.1rem;
    -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px);
}
.stTabs [data-baseweb="tab"] { height: 38px; padding: 0 20px; border-radius: 10px; color: var(--muted); background: transparent; font-size: 0.86rem; font-weight: 500; transition: all .2s ease; }
.stTabs [data-baseweb="tab"]:hover { color: var(--text); background: rgba(255,255,255,0.06); }
.stTabs [aria-selected="true"] { color: #1a1204 !important; background: linear-gradient(135deg, #FFE08A, #FFB84D) !important; font-weight: 600; box-shadow: 0 6px 18px rgba(255,184,77,0.28); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(18,28,48,0.72) 0%, rgba(10,15,29,0.88) 100%);
    -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] label p { color: var(--muted); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.12em; }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; transition: border-color .2s ease;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover { border-color: rgba(255,216,102,0.6); }

/* ---------- tabel, grafik, tombol, expander ---------- */
[data-testid="stDataFrame"] { border: 1px solid rgba(255,255,255,0.10); border-radius: 14px; overflow: hidden; box-shadow: 0 8px 28px rgba(3,8,20,0.3); }
[data-testid="stPlotlyChart"] {
    background: linear-gradient(155deg, rgba(255,255,255,0.07), rgba(255,255,255,0.025));
    -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.10); border-radius: 18px; padding: 10px 12px;
    box-shadow: 0 10px 34px rgba(3,8,20,0.32);
}
.stButton > button {
    border: 1px solid rgba(255,216,102,0.55); background: rgba(255,216,102,0.06); color: var(--gold);
    border-radius: 12px; font-weight: 500; transition: all .2s ease;
}
.stButton > button:hover { background: linear-gradient(135deg, #FFE08A, #FFB84D); color: #1a1204; border-color: transparent; box-shadow: 0 8px 22px rgba(255,184,77,0.3); }
[data-testid="stCaptionContainer"] { color: var(--muted); font-size: 0.8rem; line-height: 1.55; }
[data-testid="stExpander"] { border: 1px solid rgba(255,255,255,0.10); border-radius: 14px; background: rgba(255,255,255,0.04); }
[data-testid="stAlert"] { border-radius: 14px; border: 1px solid rgba(255,255,255,0.10); }

@media (max-width: 900px) {
    .hero-title { font-size: 2.4rem !important; }
    .block-container { padding-left: 1rem; padding-right: 1rem; }
}
"""


def inject_css() -> None:
    root = ":root{" + "".join(f"--{k}:{v};" for k, v in THEME.items()) + "}"
    # @import wajib berada paling depan, kalau tidak font diabaikan browser
    st.markdown(f"<style>{_FONTS}{root}{_CSS}</style>", unsafe_allow_html=True)


def hero(title: str, subtitle: str, status: str | None = None) -> None:
    medals = "".join(
        f'<span class="medal" style="background:{THEME[k]}"></span>' for k in ("bronze", "silver", "gold")
    )
    pill = f'<div class="pill"><span class="dot"></span>{status}</div>' if status else ""
    st.markdown(
        '<div class="eyebrow">Medallion data pipeline</div>'
        f'<div class="hero-title"><span class="medals">{medals}</span>'
        f'<span class="hero-text">{title}</span></div>'
        f'<p class="hero-sub">{subtitle}</p>{pill}',
        unsafe_allow_html=True,
    )


def style_fig(fig, height: int = 420):
    """Samakan tampilan grafik Plotly dengan tema."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=THEME["muted"], family="Sora, sans-serif", size=12),
        margin=dict(l=8, r=8, t=52, b=36),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="rgba(16,24,42,0.95)",
            bordercolor="rgba(255,216,102,0.5)",
            font=dict(color=THEME["text"], family="JetBrains Mono, monospace", size=12),
        ),
        title=dict(font=dict(size=14, color=THEME["text"]), x=0.01, xanchor="left"),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="rgba(255,255,255,0.12)",
        tickfont=dict(size=11),
        showspikes=True,
        spikecolor="rgba(255,216,102,0.5)",
        spikethickness=1,
        spikedash="dot",
        spikemode="across",
    )
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False, tickfont=dict(size=11))
    return fig


def sparkline(values, color: str) -> str:
    vals = [float(v) for v in values]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    mid = (lo + hi) / 2
    span = max(hi - lo, abs(mid) * 0.01)  # minimal rentang 1% dari harga
    lo = mid - span / 2
    n = len(vals) - 1
    pts = " ".join(f"{i / n * 100:.1f},{27 - (v - lo) / span * 24:.1f}" for i, v in enumerate(vals))
    return (
        f'<svg viewBox="0 0 100 30" preserveAspectRatio="none">'
        f'<polygon points="{pts} 100,30 0,30" fill="{color}" fill-opacity="0.12"/>'
        f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>'
    )


def ticker(items: list, active: str | None = None) -> None:
    cards = ""
    for it in items:
        up = it["change"] >= 0
        color = THEME["up"] if up else THEME["down"]
        cards += (
            f'<div class="tcard{" active" if it["key"] == active else ""}">'
            f'<div class="tname">{it["name"]}</div>'
            f'<div class="tprice">{it["price"]}</div>'
            f'<span class="tchg {"up" if up else "down"}">{"▲" if up else "▼"} {abs(it["change"]):.2f}%</span>'
            f'{sparkline(it["spark"], color)}</div>'
        )
    st.markdown(f'<div class="ticker">{cards}</div>', unsafe_allow_html=True)