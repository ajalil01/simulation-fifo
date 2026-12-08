smartqueue_learning/
├── src/
│   ├── phase1_probability.py      # numpy/matplotlib
│   ├── simpy_engine.py            # SimPy M/M/c
│   ├── ciw_engine.py              # Ciw M/M/c
│   ├── phase3_validation.py       # Ciw multi-replication + theory comparison
│   └── phase4_experiments.py      # Ciw parameter sweep → CSV
├── app/
│   └── dashboard.py               # Streamlit + Vidigi
├── notebooks/
│   ├── 01_probability.ipynb
│   ├── 02_engine_comparison.ipynb # SimPy vs Ciw side-by-side
│   └── 03_validation.ipynb
└── data/
    └── simulation_runs.csv
