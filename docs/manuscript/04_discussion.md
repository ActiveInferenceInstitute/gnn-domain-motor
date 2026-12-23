# Discussion

## What the evidence supports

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

The comparison is bounded by the recorded gate and release boundary: Publish a perturbation suite where identical errors arise from different causes. Report model recovery because multiple hidden learning mechanisms can produce similar adaptation curves.

## Relation to prior work and program context

The anchors recorded for this study @anchor27x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic 60-trial rotation sequences, synthetic participant heterogeneity and
synthetic aim reports; **no human cursor, aim-report or aftereffect records were
downloaded**. The contextual model reproduces the synthetic generator and
strongly outperforms the single-context two-rate baseline under this criterion,
but empirical mechanism interpretation Remains out of scope outside this synthetic
benchmark. See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Start with a cursor rotated relative to a hand, then tools with multiple contexts and delayed feedback. Separate fast strategic aiming from slow adaptation. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Motor learning and tool use is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
