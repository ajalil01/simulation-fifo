"""
Phase 3 — Queueing Theory Validation

Validates the Ciw FIFO engine against M/M/1 analytical results.

Key methodology:
  - Run N_REPS independent replications (different seeds)
  - Each replication produces ONE estimate per metric
  - Confidence interval from replication-level estimates (Student-t)
  - Compare against closed-form M/M/1 formulas

M/M/1 formulas (for ρ = λ/μ < 1):
  L_q = ρ² / (1 - ρ)           average queue length
  W_q = ρ / (μ(1 - ρ))         average waiting time in queue
  W   = 1 / (μ - λ)            average time in system
  L   = λ / (μ - λ)            average number in system
  ρ   = λ / μ                  utilisation
"""

import numpy as np
from scipy import stats

from ciw_engine import CiwFIFOEngine, compute_metrics


# ----------------------------------------------------------------------
# Theoretical M/M/1 formulas
# ----------------------------------------------------------------------
def mm1_theory(arrival_rate, service_rate):
    """Closed-form M/M/1 metrics. Requires rho < 1 for stability."""
    lam, mu = arrival_rate, service_rate
    rho = lam / mu
    if rho >= 1:
        raise ValueError(f"M/M/1 unstable: rho = {rho:.3f} >= 1")
    return {
        "rho": rho,
        "L_q": rho**2 / (1 - rho),
        "W_q": rho / (mu * (1 - rho)),
        "W": 1.0 / (mu - lam),
        "L": lam / (mu - lam),
    }


# ----------------------------------------------------------------------
# Multi-replication runner
# ----------------------------------------------------------------------
def run_replications(engine_class, arrival_rate, service_rate,
                     num_servers, horizon, n_reps=30):
    """
    Run n_reps independent replications. Returns a dict of arrays,
    one value per replication for each metric.
    """
    results = {
        "avg_waiting_time": [],
        "avg_time_in_system": [],
        "server_utilisation": [],
        "throughput_per_min": [],
        "n_customers": [],
    }

    for seed in range(n_reps):
        engine = engine_class(arrival_rate, service_rate, num_servers, seed=seed)
        records = engine.run(horizon)
        m = compute_metrics(records, horizon, num_servers)

        if m.get("n_customers", 0) > 0:
            results["avg_waiting_time"].append(m["avg_waiting_time"])
            results["avg_time_in_system"].append(m["avg_time_in_system"])
            results["server_utilisation"].append(m["server_utilisation"])
            results["throughput_per_min"].append(m["throughput_per_min"])
            results["n_customers"].append(m["n_customers"])

    return {k: np.array(v) for k, v in results.items()}


def t_confidence_interval(samples, confidence=0.95):
    """Two-sided Student-t CI from independent replication estimates."""
    n = len(samples)
    mean = samples.mean()
    se = samples.std(ddof=1) / np.sqrt(n)
    t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1)
    return mean, mean - t_crit * se, mean + t_crit * se, se


# ----------------------------------------------------------------------
# Validation driver
# ----------------------------------------------------------------------
def validate_mm1(arrival_rate, service_rate, horizon=480, n_reps=30):
    """
    Full M/M/1 validation: run replications, compute CIs,
    compare against theory, return a summary table.
    """
    theory = mm1_theory(arrival_rate, service_rate)

    sim = run_replications(
        CiwFIFOEngine, arrival_rate, service_rate,
        num_servers=1, horizon=horizon, n_reps=n_reps
    )

    # Map simulation metrics to theoretical counterparts
    comparisons = [
        ("W_q (avg waiting time)", sim["avg_waiting_time"], theory["W_q"]),
        ("W  (avg time in system)", sim["avg_time_in_system"], theory["W"]),
        ("rho (server utilisation)", sim["server_utilisation"], theory["rho"]),
        ("X  (throughput per min)", sim["throughput_per_min"], arrival_rate),
    ]

    print(f"{'Metric':<26} {'Simulation (95% CI)':<30} {'Theory':<10} {'Covered?':<10}")
    print("-" * 78)

    rows = []
    for name, samples, theo in comparisons:
        mean, lo, hi, se = t_confidence_interval(samples)
        covered = lo <= theo <= hi
        print(f"{name:<26} {mean:>7.4f} [{lo:>6.4f}, {hi:>6.4f}]  "
              f"{theo:>8.4f}  {'yes' if covered else 'NO':<10}")
        rows.append({
            "metric": name,
            "sim_mean": mean,
            "ci_lower": lo,
            "ci_upper": hi,
            "se": se,
            "theory": theo,
            "covered": covered,
        })

    return rows, sim, theory


if __name__ == "__main__":
    # M/M/1 with rho = 0.8 (stable)
    lam = 0.16      # 9.6 patients/hour
    mu  = 0.20      # 12 patients/hour
    print(f"M/M/1 validation: lambda = {lam}, mu = {mu}, "
          f"rho = {lam/mu:.2f}, horizon = 480 min, 30 reps\n")
    validate_mm1(lam, mu, horizon=480, n_reps=30)

