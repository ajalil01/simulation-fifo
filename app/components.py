from pathlib import Path
import pandas as pd
import streamlit as st
import ciw

from phase4_experiments import ARRIVAL_SCHEDULES, HORIZON, build_ciw_network

ROOT = Path(__file__).resolve().parent.parent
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

