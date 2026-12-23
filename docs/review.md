# Protocol, review and gate disposition

- **Question:** Did the tool change, or did the movement drift?
- **Pinned synthetic protocol:** 24 participants (16 development / 8 held out),
  60 trials, 4-trial A/B cue blocks; rotation 0° trials 1–8, +30°/−25° trials
  9–45, 0° washout 46–60; true population two-rate params
  `(0.65,0.35,0.95,0.08)` with per-participant ±0.05/±0.02 jitter, noise sd
  1.2°. Single-context two-rate model vs cue-specific contextual learner fit by
  grid search on development; scored on held-out MSE, switch MSE, aftereffect,
  washout MAE and half-life. Calibration with 3 aim-report budget compares none,
  fixed trials 16/26/36, and active threshold rule (|predicted error| ≥ 10°,
  cooldown 4). Known single-context 30° step curve reproduced by both models
  with preregistered criterion (|aftereffect| ≥ 5°, half-life ≤ 10 trials).
- **Gate satisfied locally:** disjoint participant split; recovery curve
  reproduced exactly; criterion met; contextual fit recovers true parameters;
  held-out MSE and switch MSE more than 4× lower for contextual; calibration
  budget respected; fixed schedule beats no calibration; deterministic replay.
- **Findings:** held-out MSE 197.702 (two-rate) vs 11.660 (contextual); switch
  MSE 333.021 vs 12.037; aftereffect error 19.823° vs 4.388°. Calibration MSE:
  none 13.294, fixed 10.905, active 12.496.
- **Out of scope:** human trial records, aim reports, aftereffects, more contexts,
  delayed feedback, continuous rotations, finer parameter grids and model
  recovery beyond synthetic identification.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved.
