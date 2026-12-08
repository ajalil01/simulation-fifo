Phase 1: Probability Foundation + Handwritten Poisson Process (1 day, still handwritten)
No changes. Use numpy + matplotlib to generate exponential interarrival times, Poisson counting process, and Monte Carlo convergence. This step is your "mathematical display layer" and cannot be replaced by libraries.

Phase 2: Build FIFO Engine with SimPy and Ciw in Parallel (2–3 days)
This is the core learning phase. Implement the same M/M/c FIFO queue once each with SimPy and Ciw:

SimPy path: Use generator functions to write customer processes, yield env.timeout() to simulate arrivals and services, and use simpy.Resource to manage server pools . SimPy is process-based and forces you to personally handle the customer lifecycle (arrival → queue → service → departure), which is very helpful for understanding the internals of discrete-event simulation.

Ciw path: Define a queueing network with ciw.create_network(), one line to configure exponential arrival/service distributions and number of servers, then simulate_until_max_time() to run . Ciw is queueing-network-oriented, and FIFO is built-in, so you don't need to manage event scheduling yourself.

The learning value of running both: SimPy lets you understand "how events drive the simulation," Ciw lets you understand "how queueing models are described declaratively." Both are mainstream Python discrete-event simulation tools, and using them together is far more valuable than learning just one. The code can be placed in simpy_engine.py and ciw_engine.py, with the same interface signature, making it easy to compare results later.

Phase 3: Queueing Theory Validation (1 day)
Use the Ciw version to run 25–30 replications with different seeds, calculate average waiting time, and compare with M/M/1 theoretical values . Ciw officially recommends this multi-replication approach to avoid single-run randomness . You can also use SimPy results as a second set of comparison data to see if the two tools produce statistically consistent results.

Visualization: Simulation vs. theoretical grouped bar chart; or box plots of Ciw's 25 replication results, with a horizontal line for the theoretical value.

Phase 4: Advanced Scenarios + Animated Visualization (2–3 days)

Data generation: Use Ciw to batch-run scenarios with different λ, μ, c, and service distributions, save as CSV. Ciw naturally supports multiple customer classes, time-dependent distributions, and other advanced features, which you can learn along the way .

Animated visualization (key new library): Introduce Vidigi. It is a visualization library specifically designed for SimPy and Ciw that can convert event logs into Plotly animations and directly embed them into Streamlit . You only need to export the event logs from your simulation using the helper functions provided by Vidigi, and you can generate an animation showing "customers entering the queue, being served, and leaving the system." This is far more impressive than static charts and lets you learn an actual visualization toolchain (Plotly + Streamlit integration).

Dashboard: Use Streamlit with sliders to control λ, μ, c, click "Run" to call the Ciw simulation, display Vidigi animations and statistical charts. Streamlit + simulation model is a mature combination .

