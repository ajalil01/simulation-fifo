import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from style import PANEL, MUTED, GREEN, CYAN, YELLOW, VIOLET, MAGENTA, TEXT

def render_model():
    st.header("Model view")

    # ----------------------------------------------------------------
    # A. Simulation methodology cycle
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
        (0.5, 2.0, "Real system", GREEN),
        (2.5, 2.0, "Conceptual model", CYAN),
        (4.5, 2.0, "Simulation program", YELLOW),
        (3.5, 0.5, "Results", VIOLET),
    ]
    for x, y, label, color in boxes:
        method_fig.add_shape(type="rect", x0=x-0.95, y0=y-0.35, x1=x+0.95, y1=y+0.35,
                             fillcolor=PANEL, line=dict(color=color, width=1.5))
        method_fig.add_annotation(x=x, y=y, text=f"<b>{label}</b>", showarrow=False,
                                  font=dict(size=11, color=color))
    method_fig.add_annotation(x=1.55, y=2.0, ax=1.45, ay=2.0,
                              text="analysis & modeling", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9, color=MUTED),
                              arrowcolor=MUTED)
    method_fig.add_annotation(x=3.55, y=2.0, ax=3.45, ay=2.0,
                              text="programming", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9, color=MUTED),
                              arrowcolor=MUTED)
    method_fig.add_annotation(x=4.5, y=1.0, ax=4.5, ay=0.9,
                              text="experimentation", showarrow=True, arrowhead=2,
                              axref="x", ayref="y", font=dict(size=9, color=MUTED),
                              arrowcolor=MUTED)
    method_fig.add_annotation(x=2.45, y=2.15, ax=1.55, ay=2.15, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="validation", font=dict(size=9, color=GREEN),
                              arrowcolor=GREEN)
    method_fig.add_annotation(x=4.45, y=2.15, ax=3.55, ay=2.15, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="verification", font=dict(size=9, color=GREEN),
                              arrowcolor=GREEN)
    method_fig.add_annotation(x=3.5, y=1.55, ax=3.5, ay=0.9, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="correction", font=dict(size=9, color=MAGENTA),
                              arrowcolor=MAGENTA)
    method_fig.add_annotation(x=0.5, y=2.0, ax=3.5, ay=0.5, showarrow=True,
                              arrowhead=2, axref="x", ayref="y",
                              text="interpretation & actions",
                              font=dict(size=9, color=MUTED), arrowcolor=MUTED)
    method_fig.update_xaxes(visible=False, range=[-0.6, 5.6])
    method_fig.update_yaxes(visible=False, range=[-0.1, 2.7])
    method_fig.update_layout(height=320, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(method_fig, width="stretch", theme=None)

    st.divider()

    # ----------------------------------------------------------------
    # B. DYNAMIC Petri net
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
        "The four places are: **Waiting** (patients in the queue), "
        "**Idle** (servers not currently working), **Busy** (servers currently "
        "serving), and **Done** (departed patients). **Start** consumes one "
        "Waiting and one Idle token to produce one Busy token. **End** consumes "
        "one Busy token and produces one Idle token plus one Done token. "
        "The number of servers **c** is the total number of server tokens: "
        "`Idle + Busy = c` at every marking. Note: We always start with exactly "
        "**3 patients waiting**."
    )

    PN_PLACES = ["Waiting", "Idle", "Busy", "Done"]
    PN_TRANSITIONS = {
        "Start": {"pre": ["Waiting", "Idle"], "post": ["Busy"]},
        "End":   {"pre": ["Busy"],            "post": ["Idle", "Done"]},
    }

    c_val = st.slider(
        "Number of servers (c) — controls tokens in Idle and Busy",
        min_value=1, max_value=6, value=2, key="pn_c",
    )

    if st.session_state.get("pn_c_prev") != c_val:
        st.session_state.pn_marking = {
            "Waiting": 3, "Idle": c_val, "Busy": 0, "Done": 0,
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
            st.session_state.pn_marking = {"Waiting": 3, "Idle": c_val, "Busy": 0, "Done": 0}
            st.session_state.pn_history = []
            st.rerun()

    pos = {
        "Waiting": (0.0, 0.5), "Start": (1.5, 0.5),
        "Idle": (2.8, 0.0), "Busy": (2.8, 1.0),
        "End": (4.2, 1.0), "Done": (5.5, 1.0),
    }

    fig_pn = go.Figure()

    arcs = [
        ("Waiting", "Start", MUTED), ("Idle", "Start", MUTED), ("Start", "Busy", MUTED),
        ("Busy", "End", MUTED), ("End", "Idle", MUTED), ("End", "Done", MUTED),
    ]
    for src, dst, color in arcs:
        x0, y0 = pos[src]; x1, y1 = pos[dst]
        fig_pn.add_annotation(x=x1, y=y1, ax=x0, ay=y0,
                              showarrow=True, arrowhead=2, arrowsize=1.4,
                              arrowcolor=color, arrowwidth=1.6,
                              axref="x", ayref="y")

    def draw_tokens(fig, cx, cy, n):
        if n == 0:
            return
        if n <= 4:
            positions = [(0, 0), (-0.13, 0), (0.13, 0), (0, 0.13)][:n]
        elif n <= 9:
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
                          fillcolor=YELLOW, line=dict(color=YELLOW))
        if n > 9:
            fig.add_annotation(x=cx+0.3, y=cy-0.3, text=f"+{n-9}",
                               showarrow=False, font=dict(size=9, color=YELLOW))

    for p in PN_PLACES:
        x, y = pos[p]
        if p in ("Idle", "Busy"):
            fill = "rgba(5,255,161,0.06)"
            line_col = GREEN
        else:
            fill = "rgba(0,240,255,0.06)"
            line_col = CYAN
        fig_pn.add_shape(type="circle", x0=x-0.35, y0=y-0.35, x1=x+0.35, y1=y+0.35,
                         fillcolor=fill, line=dict(color=line_col, width=2))
        
        n = st.session_state.pn_marking[p]
        fig_pn.add_annotation(x=x, y=y-0.55,
                              text=f"<b>{p}</b><br><sub>{n} token{'s' if n!=1 else ''}</sub>",
                              showarrow=False, font=dict(size=11, color=TEXT))
        draw_tokens(fig_pn, x, y, n)

    for t in PN_TRANSITIONS:
        x, y = pos[t]
        fig_pn.add_shape(type="rect", x0=x-0.06, y0=y-0.35, x1=x+0.06, y1=y+0.35,
                         fillcolor=MAGENTA, line=dict(color=MAGENTA))
        fig_pn.add_annotation(x=x, y=y-0.55, text=f"<b>{t}</b>", showarrow=False,
                              font=dict(size=11, color=MAGENTA))

    for t in enabled(st.session_state.pn_marking):
        x, y = pos[t]
        fig_pn.add_shape(type="rect", x0=x-0.10, y0=y-0.40, x1=x+0.10, y1=y+0.40,
                         fillcolor="rgba(5,255,161,0.0)",
                         line=dict(color=GREEN, width=3))

    fig_pn.update_xaxes(visible=False, range=[-0.8, 6.3])
    fig_pn.update_yaxes(visible=False, range=[-0.9, 1.8])
    fig_pn.update_layout(height=360, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_pn, width="stretch", theme=None)

    m = st.session_state.pn_marking
    en = enabled(m)
    total_servers = m["Idle"] + m["Busy"]

    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.markdown("**Current marking** M = ⟨Waiting, Idle, Busy, Done⟩")
        st.code(f"M = <{m['Waiting']}, {m['Idle']}, {m['Busy']}, {m['Done']}>", language="text")
    with mc2:
        st.markdown("**Server conservation** (Idle + Busy = c)")
        st.code(f"{m['Idle']} + {m['Busy']} = {total_servers}   (c = {c_val})", language="text")
        if total_servers != c_val:
            st.error("Conservation violated — this is a bug.")
    with mc3:
        st.markdown("**Enabled transitions**")
        st.code(", ".join(en) if en else "none (deadlock)", language="text")

    st.caption(
        "Change **c** above and the net redraws: Idle starts with c tokens, "
        "and Idle + Busy = c in every marking. Fire Start to move one patient "
        "from Waiting into Busy (using one Idle token); fire End to return the "
        "server to Idle and move the patient to Done. Green-bordered bars are "
        "enabled transitions."
    )

    st.divider()

    # ----------------------------------------------------------------
    # C. Classification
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
    # D. Four processes
    # ----------------------------------------------------------------
    st.subheader("The four processes of the station-service")
    st.markdown(
        "A station-service simulation is organised around four cooperating "
        "processes. The table maps each process to its role and to the "
        "corresponding part of the Ciw implementation."
    )
    proc = pd.DataFrame({
        "Process": ["Generator", "Controller", "Servers", "Releaser"],
        "Role": ["creates patients at the arrival times",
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

