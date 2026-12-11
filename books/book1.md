# 📖 Book 1 — The Scenario, Mathematics, and Randomness

## 1. Project scenario

Imagine a hospital reception where:

- Patients arrive randomly over time.
- The system has $c$ counters, or servers.
- If every counter is busy, patients wait in a **FIFO** (First In, First Out) queue.
- Whenever a counter becomes available, the patient at the front of the queue enters service.

The simulation covers an 8-hour period ($480$ minutes). It answers two main questions:

1. How long do patients wait?
2. How many servers are required?

## 2. Queueing-theory model

The system is described as an **M/M/c queue**.

| Component | Meaning | Current value |
|---|---|---:|
| $M$: arrivals | Poisson process | $\lambda = 12$ patients/hour, or $0.2$ patients/minute |
| $M$: service | Exponential service times | $\mu = 10$ patients/hour, or $0.1667$ patients/minute |
| $c$ | Number of servers | Variable in the experiments |

Here:

- $\lambda$ is the average arrival rate.
- $\mu$ is the average service rate.
- The mean service time is $1 / \mu = 6$ minutes.

## 3. System utilization

The utilization, $\rho$, is defined as:

$$
\rho = \frac{\lambda}{c\mu}
$$

Interpretation:

- If $\rho < 1$, the system is stable. For example, $\rho = 0.8$ means the servers are, on average, busy 80% of the time.
- If $\rho \geq 1$, arrivals occur as fast as or faster than service capacity. The queue may grow without limit.

## 4. Generating randomness

The simulation uses two probability distributions.

### Interarrival times

For a Poisson arrival process, the time between arrivals follows an exponential distribution:

$$
T = -\frac{\ln(U)}{\lambda}, \qquad U \sim \operatorname{Uniform}(0,1)
$$

### Service times

Service times use the same inverse-transform method, with the service rate $\mu$:

$$
X = -\frac{\ln(U)}{\mu}, \qquad U \sim \operatorname{Uniform}(0,1)
$$

## 5. Implementation

The script `src/phase1_probability.py` generates $20{,}000$ interarrival and service times and compares their distributions with theoretical expectations.

The generated sample mean and variance agree with the theoretical values within approximately 1%, confirming that the random-number generation is working correctly.

