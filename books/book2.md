# 📖 Book 2 — The Simulation Engines

## 1. Discrete-event simulation

A queue can be modeled as a sequence of events:

1. A patient arrives.
2. The patient starts service, or joins the waiting queue.
3. The patient leaves after service completes.

Instead of advancing the clock one millisecond at a time, **Discrete-Event Simulation (DES)** jumps directly to the time of the next event.

The project implements the same model with two independent simulation libraries.

## 2. Engine 1 — SimPy

SimPy uses a **process-based** design. Each patient follows a process:

1. Arrive at time $t$.
2. Request a server with `server.request()`.
3. Wait if every server is busy.
4. Receive service for $X$ minutes.
5. Leave the system.

SimPy manages the clock and makes the waiting behavior explicit. The implementation is in `src/simpy_engine.py`.

## 3. Engine 2 — Ciw

Ciw is a **declarative** queueing-network library. Instead of defining a patient process, the system is described with a network object:

```python
network = ciw.create_network(
    arrival_distributions=[ciw.dists.Exponential(rate=0.2)],
    service_distributions=[ciw.dists.Exponential(rate=0.1667)],
    number_of_servers=[2],
)
```

Ciw executes the complete simulation internally. The implementation is in `src/ciw_engine.py`.

## 4. Why use both engines?

SimPy and Ciw use fundamentally different implementations:

- SimPy emphasizes explicit patient processes.
- Ciw emphasizes declarative network configuration.

If both engines produce the same average waiting time, the result provides strong evidence that the model and implementation are logically consistent.

The comparison is documented in `notebooks/02_engine_comparison.ipynb`.


