import streamlit as st
import plotly.express as px
from components import run_sim
from phase4_experiments import ARRIVAL_SCHEDULES, HORIZON
from style import CYAN, MAGENTA

def render_live():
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
                               color_discrete_sequence=[CYAN])
            fig.update_traces(marker_line_width=0, opacity=0.85)
            fig.add_vline(x=5, line_dash="dash", line_color=MAGENTA,
                          annotation_text="SLA 5 min", annotation_position="top",
                          annotation_font_color=MAGENTA)
            fig.update_layout(height=360, showlegend=False, title="Waiting-time distribution")
            st.plotly_chart(fig, width="stretch", theme=None)
            st.dataframe(r[["arrival", "start", "departure", "wait", "service"]].head(25),
                         width="stretch", hide_index=True)

