# SmartQueue

Stochastic FIFO queue simulation and formal modeling — hospital reception scenario.

An 8-hour hospital reception is simulated as an M/M/c queue: patients arrive as a Poisson process, service times follow exponential / lognormal / gamma distributions, and `c` counters serve them in arrival order. The simulator is validated against M/M/1 closed-form theory, and a formal Petri-net model of the same system is drawn and executed interactively.

## What is inside

| Layer | Files | What it shows |
|---|---|---|
| Probability | `src/phase1_probability.py`, `notebooks/01_probability.ipynb` | Poisson arrivals, exponential service, Monte Carlo convergence — all verified against theory |
| FIFO engines | `src/simpy_engine.py`, `src/ciw_engine.py`, `notebooks/02_engine_comparison.ipynb` | The same M/M/c queue implemented twice (SimPy and Ciw); both agree within statistical noise |
| Validation | `src/phase3_validation.py`, `notebooks/03_validation.ipynb` | 30 replications, 95% CIs, all M/M/1 theoretical values covered; utilisation sweep from ρ=0.5 to ρ=0.99 |
| Dataset | `src/phase4_experiments.py`, `notebooks/04_experiments.ipynb` | ~1,800 runs across 3 arrival schedules × 3 service distributions × 4 server counts × 50 seeds |
| Dashboard | `app/dashboard.py` | Streamlit app with Overview, Live simulation, Queue over day, Model view |
| Formal model | inside dashboard "Model view" tab | Methodology cycle, dynamic Petri net with real tokens and firing rule, model classification, four station-service processes |

## Requirements

- Python 3.10+
- Dependencies in `requirements.txt`: `numpy`, `scipy`, `matplotlib`, `pandas`, `simpy`, `ciw`, `streamlit`, `plotly`

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
Run
bash
# 1. Generate the dataset (writes data/simulation_runs.csv)
python src/phase4_experiments.py

# 2. Launch the dashboard
streamlit run app/dashboard.py
Open http://localhost:8501.

The scenario
λ = 0.2 patients/min (12/hour)

μ = 0.1667 patients/min (10/hour, 6-minute mean service)

c = number of servers (1–4 in the dataset, 1–6 in the live dashboard)

ρ = λ / (c·μ) — utilisation; the queue is stable only when ρ < 1

What the dashboard shows
Overview — utilisation vs waiting time across all 1,800 runs, coloured by number of servers

Run simulation — a fresh Ciw simulation with sliders for c, arrival schedule, service distribution and seed; metrics plus waiting-time histogram with the 5-minute SLA line

Queue over day — minute-by-minute queue length for one simulated day, peak windows shaded

Model view — the formal modeling layer:

the simulation methodology cycle (real system → conceptual model → program → results)

an interactive Petri net of the station-service, with places Waiting, Idle, Busy, Done, transitions Start, End, real tokens, and a firing rule; the number of server tokens equals c

the model's classification (dynamic, stochastic, discrete)

the four station-service processes (Generator, Controller, Servers, Releaser)

Key results
Empirical mean and variance of generated arrivals and service times match theory within 1%.

The Ciw engine reproduces all M/M/1 theoretical metrics inside 95% confidence intervals from 30 independent replications.

The utilisation sweep from ρ = 0.5 to ρ = 0.99 shows the nonlinear waiting-time blowup as ρ → 1.

The Petri net enforces the structural invariant Idle + Busy = c at every marking.

Project structure
text
simulation-fifo/
├── src/
│   ├── phase1_probability.py
│   ├── simpy_engine.py
│   ├── ciw_engine.py
│   ├── phase3_validation.py
│   └── phase4_experiments.py
├── notebooks/
│   ├── 01_probability.ipynb
│   ├── 02_engine_comparison.ipynb
│   ├── 03_validation.ipynb
│   └── 04_experiments.ipynb
├── app/
│   └── dashboard.py
├── data/
│   └── simulation_runs.csv
├── figures/
├── requirements.txt
└── README.md
Notes
The dataset file data/simulation_runs.csv must exist before the dashboard launches; it is produced by python src/phase4_experiments.py.

All randomness is seeded; rerunning the notebooks or the generator reproduces the same figures and the same CSV.

Confidence intervals for validation are built from independent replications, not from individual customer records, to avoid the correlated-data trap.

