"""
Phase 4 — Advanced Stochastic Scenarios + Monte Carlo Dataset
Fixed: uses ciw.dists.PoissonIntervals instead of non-existent TimeDependent.
"""
import os
import numpy as np
import pandas as pd
import ciw

ARRIVAL_SCHEDULES = {
    "quiet":    [(120, 0.10), (240, 0.12), (360, 0.10), (480, 0.11)],
    "balanced": [(120, 0.12), (240, 0.20), (360, 0.16), (480, 0.14)],
    "peak":     [(120, 0.08), (240, 0.25), (360, 0.22), (480, 0.12)],
}

SERVICE_RATE = 10 / 60.0
HORIZON = 480.0
N_SEEDS = 50


def build_ciw_network(num_servers: int, schedule: list, service_dist: str):
    """Build a Ciw Network with piecewise-constant arrivals via PoissonIntervals."""
    # Extract rates and endpoints from schedule
    rates = [rate for _, rate in schedule]
    endpoints = [end for end, _ in schedule]

    # Ciw's PoissonIntervals: rates for each interval, endpoints mark interval ends.
    # The last endpoint is the max sample date; rates cycle if simulation goes beyond.
    arrival_dist = ciw.dists.PoissonIntervals(
        rates=rates,
        endpoints=endpoints,
        max_sample_date=HORIZON,
    )

    mean_service = 1.0 / SERVICE_RATE
    if service_dist == "exponential":
        svc = ciw.dists.Exponential(rate=SERVICE_RATE)
    elif service_dist == "lognormal":
        sigma = 0.6
        mu = np.log(mean_service) - (sigma ** 2) / 2
        svc = ciw.dists.Lognormal(mean=mu, sd=sigma)
    elif service_dist == "gamma":
        shape = 2.0
        scale = mean_service / shape
        svc = ciw.dists.Gamma(shape=shape, scale=scale)
    else:
        raise ValueError(f"Unknown service_dist: {service_dist}")

    return ciw.create_network(
        arrival_distributions=[arrival_dist],
        service_distributions=[svc],
        number_of_servers=[num_servers],
    )


def run_one(config: dict, seed: int):
    network = build_ciw_network(
        config["num_servers"], config["schedule"], config["service_dist"]
    )
    ciw.seed(seed)
    sim = ciw.Simulation(network)
    sim.simulate_until_max_time(HORIZON)
    recs = sim.get_all_records()
    if not recs:
        return None

    waits = np.array([r.waiting_time for r in recs])
    services = np.array([r.service_time for r in recs])
    # Fix: Ciw Record has no time_in_system, calculate manually
    tis = np.array([r.exit_date - r.arrival_date for r in recs])
    q_at_arr = np.array([r.queue_size_at_arrival for r in recs])

    return {
        "seed": seed,
        "num_servers": config["num_servers"],
        "schedule_name": config["schedule_name"],
        "service_dist": config["service_dist"],
        "n_customers": len(recs),
        "avg_waiting_time": float(waits.mean()),
        "max_waiting_time": float(waits.max()),
        "p_wait_gt_5min": float((waits > 5).mean()),
        "avg_time_in_system": float(tis.mean()),
        "avg_queue_size_at_arrival": float(q_at_arr.mean()),
        "max_queue_size_at_arrival": int(q_at_arr.max()),
        "server_utilisation": float(services.sum() / (HORIZON * config["num_servers"])),
        "throughput_per_min": len(recs) / HORIZON,
    }

def main(outdir="data"):
    os.makedirs(outdir, exist_ok=True)
    rows = []
    total = len(ARRIVAL_SCHEDULES) * 3 * 4
    done = 0

    for sched_name, schedule in ARRIVAL_SCHEDULES.items():
        for service_dist in ["exponential", "lognormal", "gamma"]:
            for num_servers in [1, 2, 3, 4]:
                config = {
                    "schedule": schedule,
                    "schedule_name": sched_name,
                    "service_dist": service_dist,
                    "num_servers": num_servers,
                }
                for seed in range(N_SEEDS):
                    row = run_one(config, seed)
                    if row is not None:
                        rows.append(row)
                done += 1
                print(f"  [{done}/{total}] {sched_name:<10} {service_dist:<12} c={num_servers}  ({len(rows)} rows)")

    df = pd.DataFrame(rows)
    path = os.path.join(outdir, "simulation_runs.csv")
    df.to_csv(path, index=False)
    print(f"\nSaved {len(df):,} rows to {path}")
    return df


if __name__ == "__main__":
    main()

