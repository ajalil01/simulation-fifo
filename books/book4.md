# 📖 Book 4 — Validation, Experiments, and the Dataset

## 1. Validation

In `notebooks/03_validation.ipynb`, the Ciw engine was run 30 times for a single-server system with:

$$
\rho = 0.8
$$

The mean waiting time was calculated, and a 95% confidence interval was constructed.

For an M/M/1 queue, the theoretical mean waiting time in the queue is:

$$
W_q = \frac{\rho}{\mu(1 - \rho)}
$$

The theoretical value falls inside the simulator's confidence interval. This provides evidence that the implementation accurately represents the model.

## 2. Experimental design

The dataset was created to test many operating conditions and support future machine-learning tasks.

The script `src/phase4_experiments.py` generated $1{,}800$ simulation runs using:

| Factor | Values |
|---|---|
| Arrival schedules | Quiet, Balanced, Peak |
| Service distributions | Exponential, Lognormal, Gamma |
| Server counts | $1$, $2$, $3$, $4$ |
| Random seeds | $50$ per configuration |

### Arrival schedules

The arrival rate $\lambda$ changes every two hours:

- **Quiet:** low arrival demand.
- **Balanced:** moderate, relatively steady demand.
- **Peak:** heavy demand during the midday rush.

This is a non-homogeneous Poisson process rather than a process with one constant arrival rate.

### Service distributions

Real hospital service times do not always follow an exponential distribution:

- **Exponential:** memoryless baseline model.
- **Lognormal:** permits a right-skewed service-time distribution.
- **Gamma:** allows alternative variability and shape behavior.

## 3. Generated dataset

The total number of runs is:

$$
3 \text{ schedules} \times 3 \text{ distributions} \times 4 \text{ server counts} \times 50 \text{ seeds}
= 1{,}800
$$

The output is stored in `data/simulation_runs.csv`. Each row contains:

- Arrival schedule.
- Service distribution.
- Number of servers.
- Random seed.
- Average waiting time.
- Utilization.
- Maximum waiting time.


