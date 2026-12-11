# SmartQueue

**Stochastic FIFO queue simulation & formal modeling — hospital reception scenario**

SmartQueue simulates an 8-hour hospital reception as an M/M/c queue. Patients arrive as a Poisson process, service times follow exponential, lognormal, or gamma distributions, and `c` counters serve them in arrival order (FIFO). The simulator is validated against M/M/1 closed-form theory, and a formal, interactive Petri-net model of the same system is drawn inside the dashboard.

---

## What is inside

| Layer | Location | What it demonstrates |
|---|---|---|
| **Environment** | `notebooks/00_setup_and_libraries.ipynb` | Python venv, library versions, minimal SimPy and Ciw examples |
| **Probability** | `notebooks/01_probability.ipynb`, `src/phase1_probability.py` | Poisson arrivals, exponential service, Monte Carlo convergence — all verified against theory |
| **FIFO engines** | `notebooks/02_engine_comparison.ipynb`, `src/simpy_engine.py`, `src/ciw_engine.py` | The same M/M/c queue implemented twice (SimPy and Ciw); both agree within statistical noise |
| **Validation** | `notebooks/03_validation.ipynb`, `src/phase3_validation.py` | 30 replications, 95% confidence intervals, all M/M/1 theoretical values covered; utilisation sweep from ρ = 0.5 to 0.99 |
| **Dataset** | `notebooks/04_experiments.ipynb`, `src/phase4_experiments.py` | ~1,800 runs across 3 arrival schedules × 3 service distributions × 4 server counts × 50 seeds |
| **Dashboard** | `app/dashboard.py`, `app/tabs/` | Interactive Streamlit app: Overview, Live simulation, Queue over day, Model view |
| **Formal model** | `app/tabs/model.py` | Methodology cycle, dynamic Petri net with real tokens and a firing rule, model classification, four station-service processes |

---

## Requirements

- Python 3.10 or newer
- All dependencies are listed in `requirements.txt`:
  `numpy`, `scipy`, `matplotlib`, `pandas`, `simpy`, `ciw`, `streamlit`, `plotly`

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
Open http://localhost:8501 in your browser.

The scenario
λ = 0.2 patients/min (12 per hour)

μ = 0.1667 patients/min (10 per hour, 6-minute mean service)

c = number of servers (1–4 in the dataset, 1–6 in the live dashboard)

ρ = λ / (c·μ) — utilisation. The queue is stable only when ρ < 1.

What the dashboard shows
Tab 1 — Overview
A scatter plot of all ~1,800 runs: utilisation ρ on the x-axis, average waiting time on the y-axis, coloured by number of servers. The vertical cluster above ρ = 1 shows the finite-horizon artefact of overloaded runs. Filters allow slicing by schedule, service distribution, and server count.

Tab 2 — Run simulation
A live Ciw simulation. Choose c, arrival schedule, service distribution, and seed; click Run. The tab reports customers served, mean wait, utilisation, and a waiting-time histogram with the 5-minute SLA line.

Tab 3 — Queue over day
Minute-by-minute queue length for one simulated day. Peak arrival windows are shaded. Shows how the queue builds during high-λ periods and recovers afterwards.

Tab 4 — Model view
The formal modeling layer:

Simulation methodology cycle — real system → conceptual model → program → results, with validation, verification, and correction checks.

Interactive Petri net — places Waiting, Idle, Busy, Done; transitions Start, End; real tokens; a firing rule. The number of server tokens equals c, and the invariant Idle + Busy = c is checked at every marking.

Model classification — dynamic, random (stochastic), discrete.

Four station-service processes — Generator, Controller, Servers, Releaser, mapped to the Ciw implementation.

Key results
Empirical mean and variance of generated arrivals and service times match theory within 1%.

The Ciw engine reproduces all M/M/1 theoretical metrics inside 95% confidence intervals from 30 independent replications.

The utilisation sweep from ρ = 0.5 to ρ = 0.99 shows the nonlinear waiting-time blowup as ρ → 1.

The Petri net enforces the structural invariant Idle + Busy = c at every marking.

Three service distributions (exponential, lognormal, gamma) calibrated to the same mean produce measurably different congestion, showing that distribution shape matters, not only its mean.

Project structure
text
simulation-fifo/
├── src/
│   ├── phase1_probability.py      # random generators + analysis
│   ├── simpy_engine.py            # SimPy M/M/c
│   ├── ciw_engine.py              # Ciw M/M/c
│   ├── phase3_validation.py       # M/M/1 theory validation
│   └── phase4_experiments.py      # parameter sweep → CSV
│
├── notebooks/
│   ├── 00_setup_and_libraries.ipynb
│   ├── 01_probability.ipynb
│   ├── 02_engine_comparison.ipynb
│   ├── 03_validation.ipynb
│   └── 04_experiments.ipynb
│
├── app/
│   ├── dashboard.py               # entry point
│   ├── style.py                   # theme and CSS
│   ├── components.py              # shared data + simulation functions
│   └── tabs/
│       ├── overview.py
│       ├── live.py
│       ├── day.py
│       └── model.py
│
├── data/
│   └── simulation_runs.csv        # ~1,800 runs (generated)
│
├── figures/                       # all PNGs from the notebooks
│
├── requirements.txt
└── README.md
Notes
The dataset file data/simulation_runs.csv must exist before the dashboard launches. It is produced by python src/phase4_experiments.py.

All randomness is seeded. Rerunning the notebooks or the generator reproduces the same figures and the same CSV.

Confidence intervals for validation are built from independent replications, not from individual customer records, to avoid the correlated-data trap.

The dashboard uses the Ciw library for the live simulation. SimPy is used for the parallel engine in src/simpy_engine.py and in the comparison notebook, so both formalisms are visible in the repository.

The formal Petri net inside the dashboard is drawn with Plotly and is fully interactive: tokens can be moved by firing transitions, and the server count c can be changed with a slider.

Related documents
Notebooks: each phase is documented in its own notebook, with markdown explanations interleaved between code cells.

Code docstrings: every module in src/ opens with a short docstring explaining what it does and why.

Dashboard tooltips and captions: every figure is accompanied by a one-sentence caption explaining what it shows and how to read it.



