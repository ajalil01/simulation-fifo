import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio

# Theme Colors
BG = "#07070d"
PANEL = "#0e0e18"
LINE = "#23233a"
TEXT = "#d7e0f0"
MUTED = "#6b7394"
CYAN = "#00f0ff"
MAGENTA = "#ff2a6d"
GREEN = "#05ffa1"
YELLOW = "#f9f871"
VIOLET = "#9d4edd"
NEON = [CYAN, MAGENTA, GREEN, YELLOW, VIOLET, "#ff9f1c"]
MONO = "JetBrains Mono, SF Mono, Menlo, Consolas, monospace"

def setup_plotly_theme():
    pio.templates["cyber"] = go.layout.Template(
        layout=dict(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family=MONO, color=TEXT, size=12),
            colorway=NEON,
            title=dict(font=dict(size=14, color=CYAN)),
            xaxis=dict(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE,
                       tickfont=dict(color=MUTED), title=dict(font=dict(color=MUTED))),
            yaxis=dict(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE,
                       tickfont=dict(color=MUTED), title=dict(font=dict(color=MUTED))),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED)),
            hoverlabel=dict(bgcolor=PANEL, bordercolor=CYAN, font=dict(family=MONO, color=TEXT)),
        )
    )
    pio.templates.default = "cyber"

def inject_css():
    st.markdown(
        """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700&display=swap');

    html, body, [class*="css"], .stApp, .stMarkdown, button, input, select, textarea {
        font-family: 'JetBrains Mono', 'SF Mono', Menlo, Consolas, monospace !important;
    }
    .stApp { background: #07070d; color: #d7e0f0; }
    header[data-testid="stHeader"] { background: transparent; }
    .block-container { padding-top: 2.2rem; max-width: 1280px; }

    /* Headings */
    h1 {
        color: #00f0ff !important; font-weight: 700 !important; letter-spacing: -0.02em;
        text-shadow: 0 0 18px rgba(0,240,255,0.45);
    }
    h2, h3 { color: #d7e0f0 !important; font-weight: 500 !important; letter-spacing: -0.01em; }
    h3 { border-left: 2px solid #ff2a6d; padding-left: 0.6rem; }
    p, li, label, .stMarkdown { color: #b9c3dc; }
    strong { color: #00f0ff; font-weight: 500; }
    [data-testid="stCaptionContainer"], .stCaption { color: #6b7394 !important; }
    hr { border-color: #23233a !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 0.25rem; border-bottom: 1px solid #23233a; }
    .stTabs [data-baseweb="tab"] {
        background: transparent; color: #6b7394; border-radius: 0; padding: 0.5rem 1rem;
        letter-spacing: 0.04em; text-transform: uppercase; font-size: 0.78rem;
    }
    .stTabs [aria-selected="true"] { color: #00f0ff !important; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #00f0ff !important; box-shadow: 0 0 10px #00f0ff; }
    .stTabs [data-baseweb="tab-border"] { background-color: #23233a !important; }

    /* Metrics */
    [data-testid="stMetric"] {
        background: #0e0e18; border: 1px solid #23233a; border-left: 2px solid #00f0ff;
        padding: 0.9rem 1.1rem; border-radius: 2px;
    }
    [data-testid="stMetricLabel"] p { color: #6b7394 !important; text-transform: uppercase; letter-spacing: 0.08em; font-size: 0.7rem; }
    [data-testid="stMetricValue"] { color: #00f0ff; font-weight: 500; }

    /* Buttons */
    .stButton > button {
        background: transparent; color: #00f0ff; border: 1px solid #00f0ff; border-radius: 2px;
        letter-spacing: 0.06em; text-transform: uppercase; font-size: 0.78rem;
        transition: all 0.15s ease;
    }
    .stButton > button:hover:not(:disabled) {
        background: #00f0ff; color: #07070d; box-shadow: 0 0 16px rgba(0,240,255,0.55); border-color: #00f0ff;
    }
    .stButton > button:disabled { color: #3a3f5c; border-color: #23233a; background: transparent; }
    .stButton > button[kind="primary"] { border-color: #ff2a6d; color: #ff2a6d; }
    .stButton > button[kind="primary"]:hover:not(:disabled) {
        background: #ff2a6d; color: #07070d; box-shadow: 0 0 16px rgba(255,42,109,0.55);
    }

    /* Inputs */
    [data-baseweb="select"] > div, [data-baseweb="input"] > div, .stNumberInput input {
        background: #0e0e18 !important; border-color: #23233a !important; border-radius: 2px !important; color: #d7e0f0 !important;
    }
    [data-baseweb="select"] > div:hover, [data-baseweb="input"] > div:focus-within { border-color: #00f0ff !important; }
    [data-baseweb="tag"] { background: #1a1a2e !important; border: 1px solid #00f0ff; border-radius: 2px; }
    [data-testid="stSlider"] [role="slider"] { background: #00f0ff !important; box-shadow: 0 0 10px #00f0ff; }
    [data-testid="stSlider"] [data-testid="stThumbValue"] { color: #00f0ff; }

    /* Code, tables, expanders */
    .stCode, [data-testid="stCode"], pre { background: #0e0e18 !important; border: 1px solid #23233a; border-radius: 2px; }
    code { color: #05ffa1 !important; background: transparent !important; }
    [data-testid="stDataFrame"] { border: 1px solid #23233a; border-radius: 2px; }
    [data-testid="stExpander"] { border: 1px solid #23233a; border-radius: 2px; background: #0a0a12; }
    [data-testid="stExpander"] summary { color: #6b7394; }
    [data-testid="stAlert"] { background: #0e0e18; border: 1px solid #23233a; border-radius: 2px; }

    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #07070d; }
    ::-webkit-scrollbar-thumb { background: #23233a; }
    ::-webkit-scrollbar-thumb:hover { background: #00f0ff; }
    </style>
    """,
        unsafe_allow_html=True,
    )

