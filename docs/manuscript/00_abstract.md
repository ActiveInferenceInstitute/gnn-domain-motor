# Abstract

**Context.** Motor learning and tool use: did the tool change, or did the movement drift? This study addresses **Did the tool change, or did the movement drift?** within the Active Inference Institute GNN program, field: Embodiment.

**Approach.** - 24 synthetic participants (16 development, 8 held-out by participant ID), 60
  trials each, 4-trial alternating cue A/B blocks: baseline trials 1–8
  (0°), perturbation trials 9–45 (+30° cue A / −25° cue B), washout trials
  46–60 (0°). Population two-rate parameters
  `[a_fast, b_fast, a_slow, b_slow] = [0.65, 0.35, 0.95, 0.08]`; deterministic
  per-participant heterogeneity ±0.05 fast / ±0.02 slow; noise sd 1.2°.
- Models compared, each fit by deterministic grid search on development
  participants only:
  - `two_rate_state_space`: single context-agnostic fast/slow adaptation.
  - `contextual_learner`: separate two-rate states per cue A/B.
- Scoring: held-out trial MSE, context-switch trial MSE, first-washout
  aftereffect error, washout MAE, and half-recovery trial error.
- Known single-context 30° step recovery curve with preregistered criterion:
  |first washout error| ≥ 5° and half-recovery ≤ 10 trials; both model classes
  independently reproduce the reference recurrence.
- Active calibration simulation on held-out participants with budget 3 aim
  reports each: `no_calibration`, `fixed_schedule` (trials 16/26/36),
  `active_large_error` (`|predicted error|` ≥ 10°, 4-trial cooldown).
- 7 tests, 5 evidence files (protocol, trial data, results, analysis, report),
  deterministic replay manifest.

**Findings.** - **Gate passes:** participant split disjoint; known recovery curve reproduced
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

**Scope.** Synthetic 60-trial rotation sequences, synthetic participant heterogeneity and
synthetic aim reports; **no human cursor, aim-report or aftereffect records were
downloaded**. The contextual model reproduces the synthetic generator and
strongly outperforms the single-context two-rate baseline under this criterion,
but empirical mechanism interpretation Remains out of scope outside this synthetic
benchmark. See docs/review.md (`docs/review.md`).

**Outlook.** The verified pilot and manuscript provide a reproducible baseline for follow-up analyses under the stated gate and release boundary. See [@fig:design], [@fig:results], [@fig:sensitivity] and [@fig:checks].

**Keywords:** embodiment; paired simulation; evidence registry; reproducibility
