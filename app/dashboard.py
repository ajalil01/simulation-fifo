"""
SmartQueue Dashboard — Phase 7 (pre-ML) with Petri-net Model tab.
Run: streamlit run app/dashboard.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "src"))

import ciw
from phase4_experiments import ARRIVAL_SCHEDULES, HORIZON, build_ciw_network

st.set_page_config(page_title="SmartQueue", layout="wide")
DATA_CSV = ROOT / "data" / "simulation_runs.csv"


@st.cache_data
def load_dataset(path):
    p = Path(path)
    return pd.read_csv(p) if p.exists() else None


@st.cache_data
def run_sim(num_servers, schedule_name, service_dist, seed):
    net = build_ciw_network(num_servers, ARRIVAL_SCHEDULES[schedule_name], service_dist)
    ciw.seed(seed)
    sim = ciw.Simulation(net)
    sim.simulate_until_max_time(HORIZON)
    recs = sim.get_all_records()
    if not recs:
        return pd.DataFrame()
    return pd.DataFrame([{
        "arrival": r.arrival_date,
        "start": r.service_start_date,
        "departure": r.exit_date,          # ← use exit_date, not departure_date
        "wait": r.waiting_time,
        "service": r.service_time,
        "q_at_arrival": r.queue_size_at_arrival,
    } for r in recs])

df = load_dataset(str(DATA_CSV))

st.title("SmartQueue")
st.caption("Stochastic FIFO simulation · hospital reception · 8-hour horizon")

if df is None:
    st.warning("Dataset not found. Run the Phase 4 generator first.")
    st.code("python src/phase4_experiments.py", language="bash")
    st.stop()

tab_overview, tab_live, tab_day, tab_model = st.tabs(
    ["Overview", "Run simulation", "Queue over day", "Model view"]
)

# ======================================================================
# OVERVIEW
# ======================================================================
with tab_overview:
    c1, c2, c3 = st.columns(3)
    c1.metric("Runs", f"{len(df):,}")
    c2.metric("Mean wait", f"{df.avg_waiting_time.mean():.1f} min")
    c3.metric("Mean utilisation", f"{df.server_utilisation.mean():.2f}")

    st.subheader("Utilisation drives waiting time nonlinearly")
    fig = px.scatter(
        df, x="server_utilisation", y="avg_waiting_time",
        color="num_servers", symbol="service_dist",
        hover_data=["schedule_name", "seed"],
        labels={"server_utilisation": "utilisation ρ", "avg_waiting_time": "avg wait (min)"},
        opacity=0.45,
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig.add_vline(x=1.0, line_dash="dot", line_color="#555", opacity=0.6,
                  annotation_text="ρ = 1 (unstable)", annotation_position="top")
    fig.update_layout(height=520, legend_title="servers")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each point is one simulation run. The vertical cluster above ρ=1 "
               "is the finite-horizon artefact of an overloaded queue.")

    with st.expander("Filter the dataset"):
        f1, f2, f3 = st.columns(3)
        s = f1.multiselect("Schedule", df.schedule_name.unique(), df.schedule_name.unique())
        d = f2.multiselect("Service dist", df.service_dist.unique(), df.service_dist.unique())
        n = f3.multiselect("Servers", sorted(df.num_servers.unique()), sorted(df.num_servers.unique()))
        filt = df[df.schedule_name.isin(s) & df.service_dist.isin(d) & df.num_servers.isin(n)]
        st.dataframe(filt.head(150), use_container_width=True, hide_index=True)

# ======================================================================
# LIVE
# ======================================================================
with tab_live:
    c1, c2, c3, c4 = st.columns(4)
    n_srv = c1.slider("Servers", 1, 6, 2)
    sched = c2.selectbox("Arrival schedule", list(ARRIVAL_SCHEDULES), index=2)
    dist = c3.selectbox("Service distribution", ["exponential", "lognormal", "gamma"])
    seed = c4.number_input("Seed", 0, 9999, 42)

    if st.button("Run", type="primary"):
        with st.spinner("Ciw simulation..."):
            r = run_sim(n_srv, sched, dist, int(seed))
        st.session_state.simulation_results = r
        st.session_state.simulation_params = (n_srv, sched, dist, int(seed))

    # Display stored simulation results if they exist and params match
    r = st.session_state.get("simulation_results", None)
    if r is not None and st.session_state.get("simulation_params", None) == (n_srv, sched, dist, int(seed)):
        if r.empty:
            st.warning("No customers served in this run.")
        else:
            k1, k2, k3 = st.columns(3)
            k1.metric("Customers", f"{len(r):,}")
            k2.metric("Mean wait", f"{r.wait.mean():.1f} min")
            k3.metric("Utilisation", f"{r.service.sum()/(HORIZON*n_srv):.2f}")

            fig = px.histogram(r, x="wait", nbins=45,
                               labels={"wait": "waiting time (min)"},
                               color_discrete_sequence=["#4C72B0"])
            fig.add_vline(x=5, line_dash="dash", line_color="#C44E52",
                          annotation_text="SLA 5 min", annotation_position="top")
            fig.update_layout(height=360, showlegend=False, title="Waiting-time distribution")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(r[["arrival", "start", "departure", "wait", "service"]].head(25),
                         use_container_width=True, hide_index=True)

# ======================================================================
# QUEUE OVER DAY
# ======================================================================
with tab_day:
    c1, c2, c3 = st.columns(3)
    n_srv_d = c1.slider("Servers", 1, 6, 2, key="d_n")
    sched_d = c2.selectbox("Arrival schedule", list(ARRIVAL_SCHEDULES), index=2, key="d_s")
    seed_d = c3.number_input("Seed", 0, 9999, 7, key="d_seed")

    r = run_sim(n_srv_d, sched_d, "exponential", int(seed_d))
    if r.empty:
        st.warning("No customers served.")
    else:
        ev = []
        for _, row in r.iterrows():
            ev.append((row["arrival"], +1))
            ev.append((row["start"], -1))
        ev.sort()
        t, q, cur = [], [], 0
        for time, delta in ev:
            cur += delta
            t.append(time); q.append(cur)

        fig = go.Figure(go.Scatter(x=t, y=q, mode="lines", line_shape="hv",
                                   line=dict(color="#4C72B0", width=1.5)))
        prev = 0
        for end, rate in ARRIVAL_SCHEDULES[sched_d]:
            if rate >= 0.22:
                fig.add_vrect(x0=prev, x1=end, fillcolor="#C44E52", opacity=0.06,
                              line_width=0, annotation_text="peak", annotation_position="top left")
            prev = end
        fig.update_layout(height=440, xaxis_title="time (min)", yaxis_title="queue length",
                          showlegend=False, title="Queue length over the day")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Peak windows shaded. The queue builds when λ approaches c·μ.")

# ======================================================================
# MODEL VIEW — Petri net diagram (conceptual counterpart to DES)
# ======================================================================
with tab_model:
    st.header("Model view: FIFO queue as a Petri net")
    st.markdown(
        "The discrete-event simulation (Ciw) and the Petri net below are two "
        "formalisms for the *same* system. Places (circles) hold tokens; "
        "transitions (bars) consume and produce tokens. The number of tokens "
        "in the **Servers** place is exactly the `c` in M/M/c."
    )

    from streamlit_flow import streamlit_flow
    from streamlit_flow.elements import StreamlitFlowNode, StreamlitFlowEdge
    from streamlit_flow.state import StreamlitFlowState

    # Build nodes and edges for an M/M/c Petri net
    c_val = st.slider("Servers (c) in the Petri net", 1, 5, 2, key="pn_c")

    if "pn_state" not in st.session_state or st.session_state.get("pn_c_prev") != c_val:
        nodes = [
            StreamlitFlowNode("arr", (0, 100),
                              {"content": "Arrivals\n(token = customer)"},
                              "input", source_position="right", target_position="left"),
            StreamlitFlowNode("q", (220, 100),
                              {"content": "Queue"},
                              "default", source_position="right", target_position="left"),
            StreamlitFlowNode("srv", (440, 100),
                              {"content": f"Servers × {c_val}"},
                              "default", source_position="right", target_position="left"),
            StreamlitFlowNode("out", (660, 100),
                              {"content": "Departed"},
                              "output", source_position="right", target_position="left"),
        ]
        edges = [
            StreamlitFlowEdge("e1", "arr", "q", animated=True),
            StreamlitFlowEdge("e2", "q", "srv", animated=True),
            StreamlitFlowEdge("e3", "srv", "out", animated=True),
        ]
        st.session_state.pn_state = StreamlitFlowState(nodes=nodes, edges=edges)
        st.session_state.pn_c_prev = c_val

    st.session_state.pn_state = streamlit_flow("pn", st.session_state.pn_state, height=260)

    st.markdown(
        f"""
**Reading the diagram.** The **Servers** place holds `c = {c_val}` tokens in the
initial marking. When the `serve` transition fires, it removes one token from
**Queue**, one from **Servers**, and after the service delay deposits the
customer token in **Departed** and returns the server token to **Servers**.

**Why a Petri net?** Stochastic Petri nets are a standard formalism for
discrete-event systems with concurrency and resource sharing [citation:2].
The `c` slider above is the Petri-net equivalent of the DES slider in the
"Run simulation" tab — same parameter, two representations.

**The choice of `PoissonIntervals` in the DES engine** solves a known bug
in naive time-dependent distributions: when arrival rates change abruptly,
a custom distribution that only looks at the *current* time can skip
entire high-rate intervals [citation:1]. `PoissonIntervals` samples
across the boundaries correctly [citation:6].
        """
    )

