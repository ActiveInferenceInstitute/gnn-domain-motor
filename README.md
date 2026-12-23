# Motor learning and tool use: did the tool change, or did the movement drift?

**Status: unreleased research preprint; no DOI assigned.** Publication-ready manuscript for Motor learning and tool use in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

Did the tool change, or did the movement drift?

## Findings

- **Gate passes:** participant split disjoint; known recovery curve reproduced
  (max abs diff 0.0 for both models; first washout −20.358°, half-recovery 1
  trial); preregistered recovery criterion met; contextual grid fit recovers
  exact population parameters `[0.65, 0.35, 0.95, 0.08]`; mechanism
  distinction rule passes; calibration budget respected; fixed schedule beats
  no calibration.
- **Held-out model comparison:**
  - `two_rate_state_space`: fitted `[0.5, 0.25, 0.98, 0.04]`, held-out MSE
    **197.702**, switch-trial MSE **333.021**, aftereffect error 19.823°,
    washout MAE 6.925°, half-life error 8.625 trials.
  - `contextual_learner`: fitted `[0.65, 0.35, 0.95, 0.08]`, held-out MSE
    **11.660**, switch-trial MSE **12.037**, aftereffect error 4.388°, washout
    MAE 3.073°, half-life error 0.125 trials.
- **Calibration simulation (held-out, budget 3):** no calibration MSE **13.294**
  (0 reports); fixed schedule **10.905** (3 reports); active large-error rule
  **12.496** (mean 2.88 reports, max 3). In this fixture fixed-schedule
  calibration beats the threshold-triggered active rule.
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-motor.pdf`, `paper/gnn-domain-motor.html` and `paper/receipt.json`.

## Scope and boundary

Publish a perturbation suite where identical errors arise from different causes. Report model recovery because multiple hidden learning mechanisms can produce similar adaptation curves.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.
