# 📖 Book 5 — The Dashboard

## 1. Frontend

The project uses **Streamlit**, a Python framework for interactive data applications, to visualize the simulation.

The application code is organized in the `app/` directory.

## 2. Dashboard tabs

### Overview

- Reads `data/simulation_runs.csv`.
- Displays utilization $\rho$ against waiting time.
- Demonstrates that waiting time increases rapidly as $\rho$ approaches $1$.

### Run Simulation

- Runs a live Ciw simulation.
- Lets the user select the server count, arrival schedule, service distribution, and random seed.
- Displays a histogram of waiting times.
- Includes a 5-minute Service-Level Agreement (SLA) reference line.

### Queue over Day

- Displays queue length minute by minute over an 8-hour day.
- Uses red shading for peak periods when queues build up.

### Model View

- Displays the Petri net.
- Presents the methodology cycle.
- Shows the model classification:
  - Dynamic.
  - Stochastic.
  - Discrete.
- Presents the four system processes:
  - Generator.
  - Controller.
  - Servers.
  - Releaser.

## 3. Code structure

| File | Responsibility |
|---|---|
| `app/dashboard.py` | Main application router and tab layout |
| `app/style.py` | Cyberpunk CSS and Plotly theme |
| `app/components.py` | Shared Ciw simulation functions |
| `app/tabs/overview.py` | Dataset plots and overview metrics |
| `app/tabs/live.py` | Live simulation interface |
| `app/tabs/day.py` | Queue length over the day |
| `app/tabs/model.py` | Methodology and Petri net view |


