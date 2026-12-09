"""
Phase 2 — Ciw FIFO Engine
Same M/M/c queue, expressed as a Ciw Network object.

Ciw is queueing-network-oriented: arrival_distributions, service_distributions,
and number_of_servers are configured declaratively. FIFO is the default
queue discipline.
"""

import ciw
import numpy as np


class CiwFIFOEngine:
    def __init__(self, arrival_rate, service_rate, num_servers, seed=42):
        self.arrival_rate = arrival_rate
        self.service_rate = service_rate
        self.num_servers = num_servers
        self.seed = seed

        self.network = ciw.create_network(
            arrival_distributions=[ciw.dists.Exponential(rate=arrival_rate)],
            service_distributions=[ciw.dists.Exponential(rate=service_rate)],
            number_of_servers=[num_servers],
        )

    def run(self, horizon):
        """Run the simulation. Returns a records list (Ciw Individual records)."""
        ciw.seed(self.seed)
        sim = ciw.Simulation(self.network)
        sim.simulate_until_max_time(horizon)
        return sim.get_all_records()


def compute_metrics(records, horizon, num_servers):
    """Compute the same metrics as the SimPy engine, from Ciw records."""
    if not records:
        return {"n_customers": 0}

    waits = np.array([r.waiting_time for r in records])
    services = np.array([r.service_time for r in records])
    tis = np.array([r.time_in_system for r in records])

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
    engine = CiwFIFOEngine(
        arrival_rate=0.2, service_rate=10/60, num_servers=2, seed=1
    )
    records = engine.run(horizon=480)
    m = compute_metrics(records, horizon=480, num_servers=2)
    for k, v in m.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

