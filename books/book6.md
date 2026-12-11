# 📖 Book 6 — Summary

## 1. Queueing mathematics

The hospital queue is modeled as an M/M/c system using:

- $\lambda$: patient arrival rate.
- $\mu$: patient service rate.
- $c$: number of servers.
- $\rho$: system utilization.

Utilization is:

$$
\rho = \frac{\lambda}{c\mu}
$$

## 2. Randomness

Random interarrival and service times are generated using:

$$
T = -\frac{\ln(U)}{r}, \qquad U \sim \operatorname{Uniform}(0,1)
$$

Here, $r$ represents the applicable arrival or service rate.

## 3. Simulation engines

- **SimPy:** process-based implementation that exposes patient behavior step by step.
- **Ciw:** declarative implementation optimized for fast batch simulations.

## 4. Validation

The simulation is compared with the theoretical M/M/1 waiting-time formula:

$$
W_q = \frac{\rho}{\mu(1 - \rho)}
$$

## 5. Formal model

A Petri net represents the queue, server states, and patient flow. It enforces the server invariant:

$$
\text{Idle} + \text{Busy} = c
$$

## 6. Experimental data

A total of $1{,}800$ simulations are stored in `data/simulation_runs.csv`, varying:

- Arrival schedules.
- Service distributions.
- Server counts.
- Random seeds.

## 7. Dashboard

The Streamlit application connects every part of the project:

- Dataset exploration.
- Live queue simulation.
- Hour-by-hour queue behavior.
- Formal model visualization.
- Machine-learning-ready experiment data.

