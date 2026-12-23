"""Reproducible exploratory pilot for Study 27 (motor learning and tool use)."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    BASELINE_TRIALS,
    CALIBRATION_BUDGET,
    CALIBRATION_COOLDOWN,
    CALIBRATION_FIXED_TRIALS,
    CALIBRATION_THRESHOLD,
    DEV_PARTICIPANTS,
    PARAM_GRID,
    PARAM_NAMES,
    PARTICIPANTS,
    PERTURBATION_END,
    POLICIES,
    RECOVERY_AFTEREFFECT_THRESHOLD,
    RECOVERY_HALF_LIFE_LIMIT,
    SEED_BASE,
    TRIALS,
    TRUE_PARAMS,
    WASHOUT_START_INDEX,
    evaluate_model,
    fit_model,
    known_recovery_curve,
    make_participants,
    simulate_calibration,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "motor-pilot-protocol/v1",
        "study": "GNN Research Study 27: Motor learning and tool use",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic rotation-sequence pilot only. No remote writes, publication, merge or deposit. No human participant data or mechanism claim beyond the synthetic fixture; participant-split synthetic records only.",
        "pinned_simulation": {
            "participants": PARTICIPANTS,
            "development_participants": DEV_PARTICIPANTS,
            "held_out_participants": PARTICIPANTS - DEV_PARTICIPANTS,
            "trials": TRIALS,
            "baseline_trials": BASELINE_TRIALS,
            "perturbation_end_trial": PERTURBATION_END,
            "washout_start_index": WASHOUT_START_INDEX,
            "seed_base": SEED_BASE,
            "true_population_params": dict(zip(PARAM_NAMES, TRUE_PARAMS)),
            "parameter_grid": [list(values) for values in PARAM_GRID],
            "participant_heterogeneity": "each participant gets deterministic +/-0.05 fast a/b and +/-0.02 slow a/b jitter around population params; held out by participant_id",
            "cue_schedule": "4-trial alternating A/B blocks starting A",
            "rotation_schedule": "0 deg trials 1-8; +30 deg (cue A) / -25 deg (cue B) trials 9-45; 0 deg trials 46-60",
            "noise_sd_deg": 1.2,
            "aim_reports": {
                "available_trials": "calibration window index 9..44 (trials 10-45); report reveals participant true adaptation for that trial and resets model fast state so total adaptation matches report",
                "budget_per_participant": CALIBRATION_BUDGET,
                "fixed_trials_index": list(CALIBRATION_FIXED_TRIALS),
                "active_rule": f"request report when |predicted error| >= {CALIBRATION_THRESHOLD} deg, cooldown {CALIBRATION_COOLDOWN} trials, budget {CALIBRATION_BUDGET}",
                "aftereffect_trial_index": WASHOUT_START_INDEX,
            },
            "anchor_note": "No human cursor/aim trial records were downloaded; synthetic rotation sequences disclose the trial-level benchmark.",
        },
        "models": {
            "two_rate_state_space": "single context-agnostic fast/slow adaptation states: x_fast' = a_fast*x_fast + b_fast*e, x_slow' = a_slow*x_slow + b_slow*e; predicted error = rotation - (x_fast+x_slow); 4 parameters fit by deterministic grid search on development participants",
            "contextual_learner": "same two-rate update maintained separately per cue A/B; 4 parameters fit by deterministic grid search on development participants",
            "scoring": "held-out trial-wise squared error, context-switch trial MSE, first-washout aftereffect error, washout MAE and half-recovery trial error",
            "known_recovery_criterion": f"single-context 30-deg step: |first washout error| >= {RECOVERY_AFTEREFFECT_THRESHOLD} deg and half-recovery <= {RECOVERY_HALF_LIFE_LIMIT} trials; both model classes must reproduce the independent recurrence",
            "mechanism_distinction_rule": "contextual held-out MSE and switch-trial MSE at least 4x lower than the two-rate state-space model, and contextual grid fit recovers true population parameters",
        },
        "gate_checks": "two-rate and contextual baselines reproduce known synthetic recovery curve with preregistered recovery criterion; held-out participant split; mechanism distinction rule passes; calibration respects equal budget and fixed schedule is compared against no calibration and active rule; deterministic replay.",
        "limitations": [
            "Synthetic trial-level rotation/cursor sequences; no human participants, aim reports or aftereffects were downloaded.",
            "Only two contexts (cues A/B), one rotation schedule family and fixed noise sd; active calibration simulation only resets model fast state on report.",
            "Parameter grid is coarse and contextual fit recovers population parameters on a synthetic contextual generator; empirical mechanism interpretation Remains out of scope.",
            "Held-out participants have deterministic parameter heterogeneity around the population parameters used for calibration; no real motor-learning claim follows.",
        ],
    }


def summarize(
    participants: list[dict],
    fit_two: dict[str, Any],
    fit_contextual: dict[str, Any],
    eval_two: dict[str, Any],
    eval_contextual: dict[str, Any],
    calibration: dict[str, Any],
    known: dict[str, Any],
) -> dict[str, Any]:
    development = [p for p in participants if p["split"] == "development"]
    held_out = [p for p in participants if p["split"] == "held_out"]
    dev_ids = {p["participant_id"] for p in development}
    held_ids = {p["participant_id"] for p in held_out}
    split_disjoint = dev_ids.isdisjoint(held_ids) and len(dev_ids) + len(held_ids) == PARTICIPANTS
    within_budget = all(
        row["max_reports_used"] <= CALIBRATION_BUDGET for row in calibration.values()
    )
    fixed_beats_none = (
        calibration["fixed_schedule"]["post_baseline_mse"]
        < calibration["no_calibration"]["post_baseline_mse"]
    )
    active_beats_none = (
        calibration["active_large_error"]["post_baseline_mse"]
        < calibration["no_calibration"]["post_baseline_mse"]
    )
    contextual_params_exact = tuple(fit_contextual["param_dict"][name] for name in PARAM_NAMES) == TRUE_PARAMS
    two_rate_params_differ = tuple(fit_two["param_dict"][name] for name in PARAM_NAMES) != TRUE_PARAMS
    mechanism_distinguished = bool(
        eval_contextual["held_out_mse"] * 4.0 <= eval_two["held_out_mse"]
        and eval_contextual["switch_trial_mse"] * 4.0 <= eval_two["switch_trial_mse"]
        and contextual_params_exact
    )
    gate = {
        "participants": len(participants),
        "development_participants": len(development),
        "held_out_participants": len(held_out),
        "participant_split_disjoint": split_disjoint,
        "known_recovery_curve_reproduced": known["checks"]["known_recovery_curve_reproduced"],
        "preregistered_recovery_criterion_met": known["checks"]["preregistered_recovery_criterion_met"],
        "contextual_parameter_recovery_exact": contextual_params_exact,
        "two_rate_parameter_fit_differs": two_rate_params_differ,
        "mechanism_distinguished": mechanism_distinguished,
        "calibration_budget_respected": within_budget,
        "calibration_fixed_beats_none": fixed_beats_none,
        "calibration_active_beats_none": active_beats_none,
        "polices_present": sorted(calibration) == sorted(POLICIES),
        "baseline_trials": BASELINE_TRIALS,
        "trial_count": TRIALS,
    }
    gate["pilot_gate_satisfied"] = bool(
        split_disjoint
        and gate["known_recovery_curve_reproduced"]
        and gate["preregistered_recovery_criterion_met"]
        and mechanism_distinguished
        and within_budget
        and fixed_beats_none
        and gate["polices_present"]
    )
    return {
        "schema": "motor-pilot-analysis/v1",
        "unit_of_analysis": "synthetic participant rotation sequence (24 participants, 16 development / 8 held out, 60 trials each)",
        "fits": {"two_rate_state_space": fit_two, "contextual_learner": fit_contextual},
        "held_out_evaluation": {
            "two_rate_state_space": eval_two,
            "contextual_learner": eval_contextual,
        },
        "calibration_simulation": calibration,
        "known_recovery_curve": known,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Motor learning and tool use pilot",
        "",
        "Local exploratory synthetic rotation-sequence pilot for GNN Research Study 27. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Participants **{gate['participants']}** (development **{gate['development_participants']}**, held out **{gate['held_out_participants']}**); participant split disjoint: **{gate['participant_split_disjoint']}**; trials **{gate['trial_count']}**.",
        f"- Known recovery curve reproduced: **{gate['known_recovery_curve_reproduced']}**; preregistered recovery criterion met: **{gate['preregistered_recovery_criterion_met']}**; contextual exact parameter recovery: **{gate['contextual_parameter_recovery_exact']}**; mechanism distinguished: **{gate['mechanism_distinguished']}**.",
        f"- Calibration budget respected: **{gate['calibration_budget_respected']}**; fixed schedule beats no calibration: **{gate['calibration_fixed_beats_none']}**; active large-error rule beats none: **{gate['calibration_active_beats_none']}**.",
        "",
        "## Fitted models and held-out evaluation",
        "",
        "| Model | Fitted params [a_f, b_f, a_s, b_s] | Dev MSE | Held-out MSE | Switch MSE | Aftereffect error | Washout MAE | Half-life error (trials) |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key in ("two_rate_state_space", "contextual_learner"):
        fit = analysis["fits"][key]
        ev = analysis["held_out_evaluation"][key]
        lines.append(
            f"| {key} | {fit['params']} | {fit['development_mse']:.3f} | {ev['held_out_mse']:.3f} | "
            f"{ev['switch_trial_mse']:.3f} | {ev['aftereffect_abs_error']:.3f} | {ev['washout_mae']:.3f} | "
            f"{ev['half_life_abs_error_trials']:.3f} |"
        )
    known = analysis["known_recovery_curve"]
    lines.extend(
        [
            "",
            f"Known single-context recovery schedule: {known['schedule']['rotation_deg']:.0f} deg step, first washout error **{known['first_washout_error']:.3f} deg** (abs {known['first_washout_abs_error']:.3f}), half-recovery **{known['half_recovery_trials']} trials**; reference max abs diff two-rate {known['two_rate_max_abs_diff']:.1e}, contextual {known['contextual_max_abs_diff']:.1e}.",
            "",
            "## Active calibration simulation (held-out participants, budget 3 reports each)",
            "",
            "| Policy | Post-baseline MSE | Mean reports used | Max reports used |",
            "|---|---:|---:|---:|",
        ]
    )
    for policy in POLICIES:
        row = analysis["calibration_simulation"][policy]
        lines.append(
            f"| {policy} | {row['post_baseline_mse']:.3f} | {row['mean_reports_used']:.2f} | {row['max_reports_used']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic 60-trial rotation sequences, synthetic participant heterogeneity and synthetic aim reports; no human cursor/aim records were downloaded. The contextual model reproduces the synthetic generator and strongly beats the single-context two-rate baseline on held-out context switches, satisfying the local identification criterion; fixed-schedule calibration reduces prediction error over no calibration while the threshold-triggered active rule improves less in this fixture. Mechanism interpretation Remains out of scope beyond this synthetic benchmark.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    participants = make_participants()
    development = [p for p in participants if p["split"] == "development"]
    held_out = [p for p in participants if p["split"] == "held_out"]
    fit_two = fit_model(development, contextual=False)
    fit_contextual = fit_model(development, contextual=True)
    eval_two = evaluate_model(held_out, fit_two["params"], contextual=False)
    eval_contextual = evaluate_model(held_out, fit_contextual["params"], contextual=True)
    calibration = {
        policy: simulate_calibration(held_out, fit_contextual["params"], policy)
        for policy in POLICIES
    }
    known = known_recovery_curve()
    results = {
        "schema": "motor-pilot-results/v1",
        "fits": {"two_rate_state_space": fit_two, "contextual_learner": fit_contextual},
        "held_out_evaluation": {
            "two_rate_state_space": eval_two,
            "contextual_learner": eval_contextual,
        },
        "calibration_simulation": calibration,
        "known_recovery_curve": known,
    }
    analysis = summarize(
        participants, fit_two, fit_contextual, eval_two, eval_contextual, calibration, known
    )
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "trial-data.json", {"schema": "motor-pilot-trials/v1", "participants": participants})
    write_json(out_dir / "results.json", results)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("motor_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "motor-manifest/v1",
            "created_by": "motor_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="motor-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "trial-data.json", "results.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 5,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
