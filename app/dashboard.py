"""
SmartQueue Dashboard — Main Entry Point.
Run: streamlit run app/dashboard.py
"""
import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "src"))
sys.path.append(str(ROOT / "app")) # So we can import tabs

from style import inject_css, setup_plotly_theme
from components import load_dataset, DATA_CSV

# 1. Page Config & Theme
st.set_page_config(page_title="SmartQueue", layout="wide")
inject_css()
setup_plotly_theme()

# 2. Load Data
df = load_dataset(str(DATA_CSV))

# 3. Header
st.title("SmartQueue")
st.caption("Stochastic FIFO simulation · hospital reception · 8-hour horizon")

if df is None:
    st.warning("Dataset not found. Run the Phase 4 generator first.")
    st.code("python src/phase4_experiments.py", language="bash")
    st.stop()

# 4. Tabs Router
tab_overview, tab_live, tab_day, tab_model = st.tabs(
    ["Overview", "Run simulation", "Queue over day", "Model view"]
)

# Import tab render functions
from tabs.overview import render_overview
from tabs.live import render_live
from tabs.day import render_day
from tabs.model import render_model

# 5. Render Tabs
with tab_overview:
    render_overview(df)

with tab_live:
    render_live()

with tab_day:
    render_day()

with tab_model:
    render_model()

