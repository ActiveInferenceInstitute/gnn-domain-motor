# Introduction

Publish a perturbation suite where identical errors arise from different causes. Report model recovery because multiple hidden learning mechanisms can produce similar adaptation curves.

This paper reports **Motor learning and tool use** in the GNN program's Adaptive sensing track at stage `Explore`. The motivating question is: **Did the tool change, or did the movement drift?** The study tests the comparison "Compare a two-rate state-space model and a contextual learner on held-out rotation sequences. Score trial-wise errors, aftereffects and recovery. Fit behavior before testing active calibration in simulation." in a bounded local design.

**Research questions and contributions.** The pilot builds: - 24 synthetic participants (16 development, 8 held-out by participant ID), 60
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
  `active_large_error` (`|predicted error|` ≥ 10°, 4-trial co It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor27x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | Did the tool change, or did the movement drift? |
| Field / program | Embodiment / Adaptive sensing |
| Mechanism | Infer mapping, context switches and sensory reliability from cursor errors and reported aim when available. Aim, sample a calibration movement or continue. Prefer accuracy with limited effort. |
| Comparison | Compare a two-rate state-space model and a contextual learner on held-out rotation sequences. Score trial-wise errors, aftereffects and recovery. Fit behavior before testing active calibration in simulation. |
| Data | Trial-level cursor, target, perturbation and feedback timing records with participant-level splits. Identify which trials supply aim reports and aftereffects. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
