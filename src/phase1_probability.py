"""
Phase 1 — Probability & Stochastic Foundations
SmartQueue project

Deliverable:
  A Python module generating random arrivals and service durations,
  with histograms, distribution analysis, and Monte Carlo demonstration.

Concepts covered:
  1. Random variables & probability distributions
  2. Exponential distribution (interarrival times, service times)
  3. Poisson process (arrival counting process N(t))
  4. Expected value & variance (empirical vs theoretical)
  5. Monte Carlo simulation (convergence of sample mean)
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# ----------------------------------------------------------------------
# Global reproducibility
# ----------------------------------------------------------------------
RNG_SEED = 42
rng = np.random.default_rng(RNG_SEED)

# ----------------------------------------------------------------------
# 1. Exponential distribution — interarrival & service times
# ----------------------------------------------------------------------
def generate_exponential(rate: float, n: int, rng) -> np.ndarray:
    """
    Draw n samples from Exponential(rate) with mean 1/rate.
    Uses the inverse-transform method explicitly so the math is visible:
        U ~ Uniform(0,1),  T = -ln(U) / rate
    """
    u = rng.uniform(0.0, 1.0, size=n)
    return -np.log(u) / rate


def analyze_exponential(samples: np.ndarray, rate: float, label: str) -> dict:
    """Empirical vs theoretical moments for an Exponential(rate)."""
    theo_mean = 1.0 / rate
    theo_var = 1.0 / (rate ** 2)
    emp_mean = float(np.mean(samples))
    emp_var = float(np.var(samples, ddof=1))
    return {
        "label": label,
        "rate": rate,
        "n": len(samples),
        "theoretical_mean": theo_mean,
        "empirical_mean": emp_mean,
        "theoretical_var": theo_var,
        "empirical_var": emp_var,
        "mean_rel_error": abs(emp_mean - theo_mean) / theo_mean,
        "var_rel_error": abs(emp_var - theo_var) / theo_var,
    }


def plot_exponential(samples, rate, label, outpath):
    """Histogram + theoretical PDF + empirical mean marker."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(samples, bins=60, density=True, alpha=0.6,
            color="#4C72B0", edgecolor="white", label="empirical")

    x = np.linspace(0, samples.max(), 400)
    ax.plot(x, stats.expon.pdf(x, scale=1 / rate),
            color="#C44E52", lw=2, label=f"theoretical Exp(rate={rate})")

    ax.axvline(samples.mean(), color="black", ls="--", lw=1,
               label=f"empirical mean = {samples.mean():.3f}")
    ax.axvline(1 / rate, color="green", ls=":", lw=1,
               label=f"theoretical mean = {1/rate:.3f}")

    ax.set_title(f"{label} — Exponential distribution fit")
    ax.set_xlabel("time (minutes)")
    ax.set_ylabel("density")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


# ----------------------------------------------------------------------
# 2. Poisson process — arrival counting process N(t)
# ----------------------------------------------------------------------
def poisson_arrivals(rate: float, horizon: float, rng) -> np.ndarray:
    """
    Generate arrival times of a homogeneous Poisson process on [0, horizon].
    Uses the exponential interarrival construction:
        T_k = T_{k-1} + Exp(rate)
    Returns a sorted array of arrival times.
    """
    times = []
    t = 0.0
    while True:
        t += generate_exponential(rate, 1, rng)[0]
        if t > horizon:
            break
        times.append(t)
    return np.array(times)


def plot_poisson_counting(rate, horizon, arrivals, outpath):
    """
    Step plot of N(t) — the counting process.
    Overlay the expected line E[N(t)] = rate * t.
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    # step plot: N(t) increments by 1 at each arrival
    ax.step(np.concatenate([[0], arrivals]),
            np.arange(0, len(arrivals) + 1),
            where="post", color="#4C72B0", lw=1.5, label="N(t) simulated")

    # theoretical expectation line
    t_line = np.linspace(0, horizon, 200)
    ax.plot(t_line, rate * t_line, color="#C44E52", ls="--",
            lw=1.5, label=f"E[N(t)] = {rate}·t")

    ax.set_title(f"Poisson counting process  (rate={rate}/min, horizon={horizon} min)")
    ax.set_xlabel("time (minutes)")
    ax.set_ylabel("N(t) — number of arrivals")
    ax.legend()
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


def poisson_count_distribution(rate, horizon, n_reps, rng):
    """
    Verify the Poisson property empirically:
        N(horizon) ~ Poisson(rate * horizon)
    by running n_reps independent realisations.
    """
    counts = np.array([
        len(poisson_arrivals(rate, horizon, rng)) for _ in range(n_reps)
    ])
    return counts


def plot_poisson_histogram(counts, rate, horizon, outpath):
    """
    Histogram of N(horizon) across replications vs theoretical Poisson PMF.
    """
    lam = rate * horizon
    fig, ax = plt.subplots(figsize=(7, 4))
    bins = np.arange(counts.min(), counts.max() + 2) - 0.5
    ax.hist(counts, bins=bins, density=True, alpha=0.6,
            color="#4C72B0", edgecolor="white", label="empirical N(horizon)")

    k = np.arange(counts.min(), counts.max() + 1)
    ax.plot(k, stats.poisson.pmf(k, mu=lam), "o-",
            color="#C44E52", lw=1.5, ms=5,
            label=f"Poisson PMF (λ·t = {lam:.1f})")

    ax.set_title(f"N({horizon} min) distribution over {len(counts)} replications")
    ax.set_xlabel("number of arrivals")
    ax.set_ylabel("probability")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


# ----------------------------------------------------------------------
# 3. Monte Carlo — convergence of the sample mean
# ----------------------------------------------------------------------
def monte_carlo_convergence(rate, n_max, rng):
    """
    Illustrate the Law of Large Numbers:
        sample mean of Exp(rate) → 1/rate as n grows.
    Returns cumulative means and running sample variance.
    """
    samples = generate_exponential(rate, n_max, rng)
    cum_mean = np.cumsum(samples) / np.arange(1, n_max + 1)
    return samples, cum_mean


def plot_mc_convergence(cum_mean, rate, outpath):
    theo = 1.0 / rate
    n = np.arange(1, len(cum_mean) + 1)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(n, cum_mean, color="#4C72B0", lw=1.2,
            label="running sample mean")
    ax.axhline(theo, color="#C44E52", ls="--", lw=1.5,
               label=f"theoretical mean = {theo:.3f}")
    ax.set_xscale("log")
    ax.set_title("Monte Carlo convergence of the sample mean (LLN)")
    ax.set_xlabel("number of samples (log scale)")
    ax.set_ylabel("cumulative mean")
    ax.legend()
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


# ----------------------------------------------------------------------
# Driver — produces all four figures + printed analysis
# ----------------------------------------------------------------------
def main(outdir="figures"):
    import os
    os.makedirs(outdir, exist_ok=True)

    # ---------- Problem parameters (hospital reception scenario) ----------
    ARRIVAL_RATE = 12 / 60.0     # 12 patients per hour → 0.2 per minute
    SERVICE_RATE = 10 / 60.0     # 10 patients per hour → 0.1667 per minute
    HORIZON = 480.0              # 8-hour working day, in minutes
    N_SAMPLES = 20_000

    print("=" * 64)
    print("Phase 1 — Probability & Stochastic Foundations")
    print("=" * 64)

    # ---------- 1. Exponential interarrival times ----------
    interarrivals = generate_exponential(ARRIVAL_RATE, N_SAMPLES, rng)
    ia_stats = analyze_exponential(interarrivals, ARRIVAL_RATE,
                                   "Interarrival times")
    plot_exponential(interarrivals, ARRIVAL_RATE,
                     "Interarrival times (Poisson arrivals)",
                     f"{outdir}/01_interarrival_exponential.png")

    # ---------- 2. Exponential service times ----------
    services = generate_exponential(SERVICE_RATE, N_SAMPLES, rng)
    sv_stats = analyze_exponential(services, SERVICE_RATE,
                                   "Service times")
    plot_exponential(services, SERVICE_RATE,
                     "Service times (exponential)",
                     f"{outdir}/02_service_exponential.png")

    # ---------- 3. Poisson counting process ----------
    arrivals = poisson_arrivals(ARRIVAL_RATE, HORIZON, rng)
    plot_poisson_counting(ARRIVAL_RATE, HORIZON, arrivals,
                         f"{outdir}/03_poisson_counting_process.png")

    # ---------- 4. Poisson count distribution over replications ----------
    counts = poisson_count_distribution(ARRIVAL_RATE, HORIZON,
                                        n_reps=2000, rng=rng)
    plot_poisson_histogram(counts, ARRIVAL_RATE, HORIZON,
                          f"{outdir}/04_poisson_count_histogram.png")

    # ---------- 5. Monte Carlo convergence ----------
    _, cum_mean = monte_carlo_convergence(ARRIVAL_RATE, 50_000, rng)
    plot_mc_convergence(cum_mean, ARRIVAL_RATE,
                       f"{outdir}/05_monte_carlo_convergence.png")

    # ---------- Print analysis ----------
    for s in (ia_stats, sv_stats):
        print(f"\n[{s['label']}]  n = {s['n']:,}   rate = {s['rate']:.4f}/min")
        print(f"  mean      theoretical = {s['theoretical_mean']:.4f}"
              f"   empirical = {s['empirical_mean']:.4f}"
              f"   rel.err = {s['mean_rel_error']*100:.2f}%")
        print(f"  variance  theoretical = {s['theoretical_var']:.4f}"
              f"   empirical = {s['empirical_var']:.4f}"
              f"   rel.err = {s['var_rel_error']*100:.2f}%")

    print(f"\n[Poisson counting process]  rate = {ARRIVAL_RATE:.4f}/min"
          f"  horizon = {HORIZON:.0f} min")
    print(f"  expected N(horizon) = {ARRIVAL_RATE * HORIZON:.2f}")
    print(f"  simulated  N(horizon) = {len(arrivals)}")
    print(f"  across 2000 replications: mean N = {counts.mean():.2f},"
          f"  var N = {counts.var():.2f}"
          f"  (theory: mean = var = λ·t = {ARRIVAL_RATE * HORIZON:.2f})")

    print(f"\n[Monte Carlo]  after 50,000 samples,"
          f"  running mean = {cum_mean[-1]:.4f}"
          f"  (target {1/ARRIVAL_RATE:.4f})")
    print(f"\nAll figures saved to ./{outdir}/")


if __name__ == "__main__":
    main()

