"""
Phase 2 — SimPy FIFO Engine
M/M/c queue: Poisson arrivals, exponential service, c servers, FIFO discipline.

SimPy models the system as processes:
  - arrival_generator: creates customers at exponential interarrival times
  - customer: requests a server (simpy.Resource), waits, serves, releases
"""

import simpy
import numpy as np


class SimPyFIFOEngine:
    def __init__(self, arrival_rate, service_rate, num_servers, seed=42):
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.num_servers = num_servers
        self.rng = np.random.default_rng(seed)

        # Records: one dict per customer
        self.records = []

    def _customer(self, env, customer_id, servers):
        arrival_time = env.now

        with servers.request() as req:
            yield req                          # wait for a free server
            start_service = env.now
            wait = start_service - arrival_time

            service_time = self.rng.exponential(1.0 / self.service_rate)
            yield env.timeout(service_time)    # occupy the server

            departure_time = env.now

        self.records.append({
            "customer_id": customer_id,
            "arrival_time": arrival_time,
            "start_service": start_service,
            "departure_time": departure_time,
            "waiting_time": wait,
            "service_time": service_time,
            "time_in_system": departure_time - arrival_time,
        })

    def _arrival_generator(self, env, servers):
        customer_id = 0
        while True:
            interarrival = self.rng.exponential(1.0 / self.arrival_rate)
            yield env.timeout(interarrival)
            customer_id += 1
            env.process(self._customer(env, customer_id, servers))

    def run(self, horizon):
        """Run the simulation for `horizon` minutes. Returns a records list."""
        self.records = []
        env = simpy.Environment()
        servers = simpy.Resource(env, capacity=self.num_servers)
        env.process(self._arrival_generator(env, servers))
        env.run(until=horizon)
        return self.records


def compute_metrics(records, horizon, num_servers):
    """Compute standard queueing metrics from a records list."""
    if not records:
        return {"n_customers": 0}

    waits = np.array([r["waiting_time"] for r in records])
    services = np.array([r["service_time"] for r in records])
    tis = np.array([r["time_in_system"] for r in records])

    total_busy_time = services.sum()
    utilisation = total_busy_time / (horizon * num_servers)

    return {
        "n_customers": len(records),
        "avg_waiting_time": float(waits.mean()),
        "avg_service_time": float(services.mean()),
        "avg_time_in_system": float(tis.mean()),
        "max_waiting_time": float(waits.max()),
        "p_wait_gt_5min": float((waits > 5).mean()),
        "server_utilisation": float(utilisation),
        "throughput_per_min": len(records) / horizon,
    }


# ---- quick self-test ----
if __name__ == "__main__":
    engine = SimPyFIFOEngine(
        arrival_rate=0.2, service_rate=10/60, num_servers=2, seed=1
    )
    records = engine.run(horizon=480)
    m = compute_metrics(records, horizon=480, num_servers=2)
    for k, v in m.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

