import streamlit as st
import plotly.graph_objects as go
from components import run_sim
from phase4_experiments import ARRIVAL_SCHEDULES
from style import CYAN, MAGENTA

def render_day():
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
        
        t, q, cur = [0.0], [0], 0
        for time, delta in ev:
            cur = max(0, cur + delta)
            t.append(time)
            q.append(cur)

        fig = go.Figure(go.Scatter(x=t, y=q, mode="lines", line_shape="hv",
                                   line=dict(color=CYAN, width=1.6),
                                   fill="tozeroy", fillcolor="rgba(0,240,255,0.07)"))
        prev = 0
        for end, rate in ARRIVAL_SCHEDULES[sched_d]:
            if rate >= 0.22:
                fig.add_vrect(x0=prev, x1=end, fillcolor=MAGENTA, opacity=0.10,
                              line_width=0, annotation_text="peak", annotation_position="top left",
                              annotation_font_color=MAGENTA)
            prev = end
        fig.update_layout(height=440, xaxis_title="time (min)", yaxis_title="queue length",
                          showlegend=False, title="Queue length over the day")
        st.plotly_chart(fig, width="stretch", theme=None)
        st.caption("Peak windows shaded. The queue builds when λ approaches c·μ.")

