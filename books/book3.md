# 📖 Book 3 — The Formal Model

## 1. Methodology cycle

A simulation project follows the following cycle:

```text
Real System
    ↓
Conceptual Model
    ↓
Simulation Program
    ↓
Results
    ↓
Validation and Verification
```

In this project:

| Stage | Model element |
|---|---|
| Real system | Hospital reception |
| Conceptual model | M/M/c queue and Petri net |
| Simulation program | Ciw and SimPy implementations |
| Results | Waiting times and queue metrics |

The model is validated, and the implementation is verified and corrected when needed. The methodology is displayed in the **Model** tab of the dashboard.

## 2. Petri net structure

A Petri net represents the system with four components:

- **Places** (circles): conditions or states.
- **Transitions** (bars): events that can occur.
- **Tokens** (dots): patients or resources.
- **Arcs** (arrows): connections between places and transitions.

A transition fires only when every required input place contains a token. Firing removes tokens from input places and adds tokens to output places.

## 3. Hospital queue as a Petri net

### Places

- **Waiting:** patients in the queue.
- **Idle:** available servers.
- **Busy:** servers currently serving patients.
- **Done:** completed patients.

### Transitions

- **Start service:** moves one patient from Waiting to service.
- **End service:** releases a busy server and completes the patient.

### Transition rules

```text
Start: Waiting + Idle  →  Busy
End:   Busy            →  Idle + Done
```

The dashboard implementation is in `app/tabs/model.py`. With $c$ servers, the net satisfies:

$$
\text{Idle} + \text{Busy} = c
$$

This invariant confirms that servers are never created or lost by the model.


