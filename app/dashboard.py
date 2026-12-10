"""
SmartQueue Dashboard — Phase 7 (pre-ML).
Model view draws the formal diagrams that underpin the project:
the methodology cycle, the Petri net with real tokens and a firing rule,
the model classification, and the four station-service processes.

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
        "departure": r.exit_date,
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
    st.plotly_chart(fig, width="stretch")
    st.caption("Each point is one simulation run. The vertical cluster above ρ=1 "
               "is the finite-horizon artefact of an overloaded queue.")

    with st.expander("Filter the dataset"):
        f1, f2, f3 = st.columns(3)
        s = f1.multiselect("Schedule", df.schedule_name.unique(), df.schedule_name.unique())
        d = f2.multiselect("Service dist", df.service_dist.unique(), df.service_dist.unique())
        n = f3.multiselect("Servers", sorted(df.num_servers.unique()), sorted(df.num_servers.unique()))
        filt = df[df.schedule_name.isin(s) & df.service_dist.isin(d) & df.num_servers.isin(n)]
        st.dataframe(filt.head(150), width="stretch", hide_index=True)

# ======================================================================
# LIVE SIMULATION
# ======================================================================
with tab_live:
    c1, c2, c3, c4 = st.columns(4)
    n_srv = c1.slider("Servers", 1, 6, 2)
    sched = c2.selectbox("Arrival schedule", list(ARRIVAL_SCHEDULES), index=2)
    dist = c3.selectbox("Service distribution", ["exponential", "lognormal", "gamma"])
    seed = c4.number_input("Seed", 0, 9999, 42)

    if st.button("Run", type="primary"):
        with st.spinner("Ciw simulation..."):
            st.session_state.sim_results = run_sim(n_srv, sched, dist, int(seed))
            st.session_state.sim_params = (n_srv, sched, dist, int(seed))

    r = st.session_state.get("sim_results", None)
    if r is not None and st.session_state.get("sim_params", None) == (n_srv, sched, dist, int(seed)):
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
            st.plotly_chart(fig, width="stretch")
            st.dataframe(r[["arrival", "start", "departure", "wait", "service"]].head(25),
                         width="stretch", hide_index=True)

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
        st.plotly_chart(fig, width="stretch")
        st.caption("Peak windows shaded. The queue builds when λ approaches c·μ.")

# ======================================================================
# MODEL VIEW
# ======================================================================
with tab_model:
    st.header("Model view")

    # ----------------------------------------------------------------
    # A. Simulation methodology cycle (unchanged)
    # ----------------------------------------------------------------
    st.subheader("Simulation methodology cycle")
    st.markdown(
        "This figure shows how a simulation project moves between four boxes. "
        "**Real system** is the hospital reception. **Conceptual model** is the "
        "abstract description (the M/M/c queue and its Petri net). **Simulation "
        "program** is the Ciw engine. **Results** are the metrics in the dataset. "
        "The solid arrows go forward; the dashed arrows are the checks that keep "
        "the loop honest."
    )
    method_fig = go.Figure()
    boxes = [
        (0.5, 2.0, "Real system", "#d4f0e0"),
        (2.5, 2.0, "Conceptual model", "#d6e6fa"),
        (4.5, 2.0, "Simulation program", "#fdf0cc"),
        (3.5, 0.5, "Results", "#e8e8ee"),
    ]
    for x, y, label, color in boxes:
        method_fig.add_shape(type="rect", x0=x-0.95, y0=y-0.35, x1=x+0.95, y1=y+0.35,
                             fillcolor=color, line=dict(color="#444", width=1.5))
        method_fig.add_annotation(x=x, y=y, text=f"<b>{label}</b>", showarrow=False,
                                  font=dict(size=11))
    method_fig.add_annotation(x=1.55, y=2.0, ax=1.45, ay=2.0,
                              text="analysis & modeling", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9))
    method_fig.add_annotation(x=3.55, y=2.0, ax=3.45, ay=2.0,
                              text="programming", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9))
    method_fig.add_annotation(x=4.5, y=1.0, ax=4.5, ay=0.9,
                              text="experimentation", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9))
    method_fig.add_annotation(x=2.45, y=2.15, ax=1.55, ay=2.15, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="validation", font=dict(size=9, color="#2a7"),
                              arrowcolor="#2a7")
    method_fig.add_annotation(x=4.45, y=2.15, ax=3.55, ay=2.15, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="verification", font=dict(size=9, color="#2a7"),
                              arrowcolor="#2a7")
    method_fig.add_annotation(x=3.5, y=1.55, ax=3.5, ay=0.9, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="correction", font=dict(size=9, color="#c44"),
                              arrowcolor="#c44")
    method_fig.add_annotation(x=0.5, y=2.0, ax=3.5, ay=0.5, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="interpretation & actions",
                              font=dict(size=9), arrowcolor="#555")
    method_fig.update_xaxes(visible=False, range=[-0.6, 5.6])
    method_fig.update_yaxes(visible=False, range=[-0.1, 2.7])
    method_fig.update_layout(height=320, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(method_fig, width="stretch")

    st.divider()

    # ----------------------------------------------------------------
    # B. DYNAMIC Petri net — the number of servers c controls the marking
    # ----------------------------------------------------------------
    st.subheader("Petri net of the station-service")

    st.markdown(
        "A Petri net has two node types. **Places** (circles) hold tokens that "
        "represent resources or customers. **Transitions** (bars) are events. "
        "**Arcs** connect a place to a transition (input) or a transition to a "
        "place (output). A transition is **enabled** when every input place "
        "holds at least one token; firing moves one token from each input place "
        "to each output place. The token distribution is the **marking** — the "
        "state of the model."
    )
    st.markdown(
        "The four places are: **Waiting** (customers in the FIFO queue), "
        "**Idle** (servers not currently working), **Busy** (servers currently "
        "serving), and **Done** (departed customers). **Start** consumes one "
        "Waiting and one Idle token to produce one Busy token. **End** consumes "
        "one Busy token and produces one Idle token plus one Done token. "
        "The number of servers **c** is the total number of server tokens: "
        "`Idle + Busy = c` at every marking."
    )

    PN_PLACES = ["Waiting", "Idle", "Busy", "Done"]
    PN_TRANSITIONS = {
        "Start": {"pre": ["Waiting", "Idle"], "post": ["Busy"]},
        "End":   {"pre": ["Busy"],            "post": ["Idle", "Done"]},
    }

    # --- Server-count slider drives the whole net ---
    c_val = st.slider(
        "Number of servers (c) — controls tokens in Idle and Busy",
        min_value=1, max_value=6, value=2, key="pn_c",
    )

    # Reset the marking whenever c changes
    if st.session_state.get("pn_c_prev") != c_val:
        st.session_state.pn_marking = {
            "Waiting": 3,
            "Idle": c_val,
            "Busy": 0,
            "Done": 0,
        }
        st.session_state.pn_history = []
        st.session_state.pn_c_prev = c_val

    def enabled(marking):
        return [t for t, spec in PN_TRANSITIONS.items()
                if all(marking[p] >= 1 for p in spec["pre"])]

    def fire(marking, transition):
        new = dict(marking)
        for p in PN_TRANSITIONS[transition]["pre"]:
            new[p] -= 1
        for p in PN_TRANSITIONS[transition]["post"]:
            new[p] += 1
        return new

    # --- Controls ---
    ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 2])
    with ctrl1:
        if st.button("Fire Start", disabled="Start" not in enabled(st.session_state.pn_marking)):
            st.session_state.pn_marking = fire(st.session_state.pn_marking, "Start")
            st.session_state.pn_history.append("Start")
            st.rerun()
    with ctrl2:
        if st.button("Fire End", disabled="End" not in enabled(st.session_state.pn_marking)):
            st.session_state.pn_marking = fire(st.session_state.pn_marking, "End")
            st.session_state.pn_history.append("End")
            st.rerun()
    with ctrl3:
        if st.button("Reset to initial marking"):
            st.session_state.pn_marking = {
                "Waiting": 3, "Idle": c_val, "Busy": 0, "Done": 0,
            }
            st.session_state.pn_history = []
            st.rerun()

    # --- Layout positions ---
    pos = {
        "Waiting": (0.0, 0.5),
        "Start":   (1.5, 0.5),
        "Idle":    (2.8, 0.0),
        "Busy":    (2.8, 1.0),
        "End":     (4.2, 1.0),
        "Done":    (5.5, 1.0),
    }

    fig_pn = go.Figure()

    arcs = [
        ("Waiting", "Start", "#888"),
        ("Idle", "Start", "#888"),
        ("Start", "Busy", "#888"),
        ("Busy", "End", "#888"),
        ("End", "Idle", "#888"),
        ("End", "Done", "#888"),
    ]
    for src, dst, color in arcs:
        x0, y0 = pos[src]; x1, y1 = pos[dst]
        fig_pn.add_annotation(x=x1, y=y1, ax=x0, ay=y0,
                              showarrow=True, arrowhead=2, arrowsize=1.4,
                              arrowcolor=color, arrowwidth=1.6,
                              axref="x", ayref="y")

    # --- Helper: draw n tokens inside a place, arranged in a small grid ---
    def draw_tokens(fig, cx, cy, n):
        if n == 0:
            return
        if n <= 4:
            positions = [(0, 0), (-0.13, 0), (0.13, 0), (0, 0.13)][:n]
        elif n <= 9:
            # 3x3 grid
            positions = [
                (-0.15, 0.15), (0, 0.15), (0.15, 0.15),
                (-0.15, 0),    (0, 0),    (0.15, 0),
                (-0.15, -0.15), (0, -0.15), (0.15, -0.15),
            ][:n]
        else:
            positions = [(0, 0)]
        for dx, dy in positions:
            fig.add_shape(type="circle",
                          x0=cx+dx-0.055, y0=cy+dy-0.055,
                          x1=cx+dx+0.055, y1=cy+dy+0.055,
                          fillcolor="#111", line=dict(color="#111"))
        if n > 9:
            fig.add_annotation(x=cx+0.3, y=cy-0.3, text=f"+{n-9}",
                               showarrow=False, font=dict(size=9, color="#111"))

    # --- Draw places + tokens ---
    for p in PN_PLACES:
        x, y = pos[p]
        # Colour Idle / Busy differently to show they are server places
        if p in ("Idle", "Busy"):
            fill = "#e6f4ea"  # green tint = server places
            line_col = "#2e7d32"
        else:
            fill = "#e8f2ff"
            line_col = "#2266aa"
        fig_pn.add_shape(type="circle", x0=x-0.35, y0=y-0.35, x1=x+0.35, y1=y+0.35,
                         fillcolor=fill, line=dict(color=line_col, width=2))
        # Label under the circle, with token count
        n = st.session_state.pn_marking[p]
        fig_pn.add_annotation(x=x, y=y-0.55,
                              text=f"<b>{p}</b><br><sub>{n} token{'s' if n!=1 else ''}</sub>",
                              showarrow=False, font=dict(size=11))
        draw_tokens(fig_pn, x, y, n)

    # --- Draw transitions ---
    for t in PN_TRANSITIONS:
        x, y = pos[t]
        fig_pn.add_shape(type="rect", x0=x-0.06, y0=y-0.35, x1=x+0.06, y1=y+0.35,
                         fillcolor="#222", line=dict(color="#222"))
        fig_pn.add_annotation(x=x, y=y-0.55, text=f"<b>{t}</b>", showarrow=False,
                              font=dict(size=11))

    # Highlight enabled transitions with a green glow
    for t in enabled(st.session_state.pn_marking):
        x, y = pos[t]
        fig_pn.add_shape(type="rect", x0=x-0.10, y0=y-0.40, x1=x+0.10, y1=y+0.40,
                         fillcolor="rgba(46,125,50,0.0)",
                         line=dict(color="#2e7d32", width=3))

    fig_pn.update_xaxes(visible=False, range=[-0.8, 6.3])
    fig_pn.update_yaxes(visible=False, range=[-0.9, 1.8])
    fig_pn.update_layout(height=360, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_pn, width="stretch")

    # --- Marking + conservation check ---
    m = st.session_state.pn_marking
    en = enabled(m)
    total_servers = m["Idle"] + m["Busy"]

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.markdown("**Current marking** M = ⟨Waiting, Idle, Busy, Done⟩")
        st.code(f"M = <{m['Waiting']}, {m['Idle']}, {m['Busy']}, {m['Done']}>",
                language="text")
    with mc2:
        st.markdown("**Server conservation** (Idle + Busy = c)")
        st.code(f"{m['Idle']} + {m['Busy']} = {total_servers}   (c = {c_val})",
                language="text")
        if total_servers != c_val:
            st.error("Conservation violated — this is a bug.")
    with mc3:
        st.markdown("**Enabled transitions**")
        st.code(", ".join(en) if en else "none (deadlock)", language="text")

    st.caption(
        "Change **c** above and the net redraws: Idle starts with c tokens, "
        "and Idle + Busy = c in every marking. Fire Start to move one customer "
        "from Waiting into Busy (using one Idle token); fire End to return the "
        "server to Idle and move the customer to Done. Green-bordered bars are "
        "enabled transitions."
    )

    st.divider()

    # ----------------------------------------------------------------
    # C. Classification of the model
    # ----------------------------------------------------------------
    st.subheader("Classification of the model")
    st.markdown(
        "Simulation models are classified along three axes. The SmartQueue "
        "model sits at the position described below."
    )
    cls1, cls2, cls3 = st.columns(3)
    cls1.markdown(
        "**Static vs dynamic**\n\n"
        "**Dynamic.** State variables change when events occur — an arrival, "
        "a service start, a departure. The queue length is a function of time."
    )
    cls2.markdown(
        "**Deterministic vs random**\n\n"
        "**Random (stochastic).** Interarrival and service times are drawn "
        "from probability distributions, so the results are estimates whose "
        "spread across replications must be measured."
    )
    cls3.markdown(
        "**Continuous vs discrete**\n\n"
        "**Discrete.** State changes only at a finite, countable set of "
        "instants — the event times. Time advances by next-event."
    )
    st.markdown(
        "The model is **abstract (procedural)**: it is evaluated by "
        "experimentation. Closed-form answers exist only for the M/M/c "
        "restriction; the dataset in Phase 4 comes from running the engine."
    )

    st.divider()

    # ----------------------------------------------------------------
    # D. The four processes of the station-service
    # ----------------------------------------------------------------
    st.subheader("The four processes of the station-service")
    st.markdown(
        "A station-service simulation is organised around four cooperating "
        "processes. The table maps each process to its role and to the "
        "corresponding part of the Ciw implementation."
    )
    proc = pd.DataFrame({
        "Process": ["Generator", "Controller", "Servers", "Releaser"],
        "Role": ["creates customers at the arrival times",
                 "decides when servers become active",
                 "executes service for the configured number of servers",
                 "records departures and frees the server"],
        "In the implementation": ["arrival distribution",
                                   "number of servers",
                                   "service distribution",
                                   "exit event / record"],
    })
    st.dataframe(proc, width="stretch", hide_index=True)

    st.caption(
        "In a single-server station, the generator and controller can be the "
        "same process, and the server and releaser can be the same process. "
        "In the multi-server case they separate cleanly."
    )

