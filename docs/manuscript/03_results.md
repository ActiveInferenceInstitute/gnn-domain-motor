# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic rotation-sequence pilot for GNN Research Study 27. No remote write or public release occurred.

## Gate checks

- Participants **24** (development **16**, held out **8**); participant split disjoint: **True**; trials **60**.
- Known recovery curve reproduced: **True**; preregistered recovery criterion met: **True**; contextual exact parameter recovery: **True**; mechanism distinguished: **True**.
- Calibration budget respected: **True**; fixed schedule beats no calibration: **True**; active large-error rule beats none: **True**.

## Fitted models and held-out evaluation

| Model | Fitted params [a_f, b_f, a_s, b_s] | Dev MSE | Held-out MSE | Switch MSE | Aftereffect error | Washout MAE | Half-life error (trials) |
|---|---|---:|---:|---:|---:|---:|---:|
| two_rate_state_space | [0.5, 0.25, 0.98, 0.04] | 193.834 | 197.702 | 333.021 | 19.823 | 6.925 | 8.625 |
| contextual_learner | [0.65, 0.35, 0.95, 0.08] | 6.458 | 11.660 | 12.037 | 4.388 | 3.073 | 0.125 |

Known single-context recovery schedule: 30 deg step, first washout error **-20.358 deg** (abs 20.358), half-recovery **1 trials**; reference max abs diff two-rate 0.0e+00, contextual 0.0e+00.

## Active calibration simulation (held-out participants, budget 3 reports each)

| Policy | Post-baseline MSE | Mean reports used | Max reports used |
|---|---:|---:|---:|
| no_calibration | 13.294 | 0.00 | 0 |
| fixed_schedule | 10.905 | 3.00 | 3 |
| active_large_error | 12.496 | 2.88 | 3 |

## Interpretation boundary

Synthetic 60-trial rotation sequences, synthetic participant heterogeneity and synthetic aim reports; no human cursor/aim records were downloaded. The contextual model reproduces the synthetic generator and strongly beats the single-context two-rate baseline on held-out context switches, satisfying the local identification criterion; fixed-schedule calibration reduces prediction error over no calibration while the threshold-triggered active rule improves less in this fixture. Mechanism interpretation Remains out of scope beyond this synthetic benchmark.
