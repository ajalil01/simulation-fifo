import streamlit as st
import plotly.express as px
from style import CYAN, MAGENTA, VIOLET, NEON

def render_overview(df):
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
        opacity=0.6,
        color_discrete_sequence=NEON,
        color_continuous_scale=[CYAN, VIOLET, MAGENTA],
    )
    fig.update_traces(marker=dict(size=7, line=dict(width=0)))
    fig.add_vline(x=1.0, line_dash="dot", line_color=MAGENTA, opacity=0.8,
                  annotation_text="ρ = 1 (unstable)", annotation_position="top",
                  annotation_font_color=MAGENTA)
    fig.update_layout(height=520, legend_title="servers")
    st.plotly_chart(fig, width="stretch", theme=None)
    st.caption("Each point is one simulation run. The vertical cluster above ρ=1 "
               "is the finite-horizon artefact of an overloaded queue.")

    with st.expander("Filter the dataset"):
        f1, f2, f3 = st.columns(3)
        s = f1.multiselect("Schedule", df.schedule_name.unique(), df.schedule_name.unique())
        d = f2.multiselect("Service dist", df.service_dist.unique(), df.service_dist.unique())
        n = f3.multiselect("Servers", sorted(df.num_servers.unique()), sorted(df.num_servers.unique()))
        filt = df[df.schedule_name.isin(s) & df.service_dist.isin(d) & df.num_servers.isin(n)]
        st.dataframe(filt.head(150), width="stretch", hide_index=True)

