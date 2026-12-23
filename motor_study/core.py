"""Synthetic participant rotation sequences, two-rate/contextual models and calibration for Study 27."""

from __future__ import annotations

import math
import random
import statistics

SEED_BASE = 27000
PARTICIPANTS = 24
DEV_PARTICIPANTS = 16
TRIALS = 60
BASELINE_TRIALS = 8
PERTURBATION_END = 45
WASHOUT_START_INDEX = 45
TRUE_PARAMS = (0.65, 0.35, 0.95, 0.08)
PARAM_GRID = (
    (0.50, 0.65, 0.80),
    (0.25, 0.35, 0.45),
    (0.90, 0.95, 0.98),
    (0.04, 0.08, 0.12),
)
PARAM_NAMES = ("a_fast", "b_fast", "a_slow", "b_slow")
CALIBRATION_BUDGET = 3
CALIBRATION_FIXED_TRIALS = (15, 25, 35)
CALIBRATION_THRESHOLD = 10.0
CALIBRATION_COOLDOWN = 4
POLICIES = ("no_calibration", "fixed_schedule", "active_large_error")
RECOVERY_AFTEREFFECT_THRESHOLD = 5.0
RECOVERY_HALF_LIFE_LIMIT = 10


def _participant_params(participant_id: int) -> tuple[float, ...]:
    rng = random.Random(SEED_BASE + 9000 + participant_id * 17)
    return (
        round(TRUE_PARAMS[0] + rng.choice([-0.05, 0.0, 0.05]), 9),
        round(TRUE_PARAMS[1] + rng.choice([-0.05, 0.0, 0.05]), 9),
        round(TRUE_PARAMS[2] + rng.choice([-0.02, 0.0, 0.02]), 9),
        round(TRUE_PARAMS[3] + rng.choice([-0.02, 0.0, 0.02]), 9),
    )


def make_participants() -> list[dict]:
    participants = []
    for participant_id in range(PARTICIPANTS):
        params = _participant_params(participant_id)
        a_fast, b_fast, a_slow, b_slow = params
        cues = []
        rotations = []
        noise = []
        noise_rng = random.Random(SEED_BASE + 5000 + participant_id * 131)
        for trial in range(1, TRIALS + 1):
            cue = "A" if ((trial - 1) // 4) % 2 == 0 else "B"
            if trial <= BASELINE_TRIALS:
                rotation = 0.0
            elif trial <= PERTURBATION_END:
                rotation = 30.0 if cue == "A" else -25.0
            else:
                rotation = 0.0
            cues.append(cue)
            rotations.append(rotation)
            noise.append(noise_rng.gauss(0.0, 1.2))
        x_fast = {"A": 0.0, "B": 0.0}
        x_slow = {"A": 0.0, "B": 0.0}
        observed_errors = []
        true_adaptation = []
        for index in range(TRIALS):
            cue = cues[index]
            adaptation = x_fast[cue] + x_slow[cue]
            true_adaptation.append(adaptation)
            observed = rotations[index] - adaptation + noise[index]
            observed_errors.append(observed)
            x_fast[cue] = a_fast * x_fast[cue] + b_fast * observed
            x_slow[cue] = a_slow * x_slow[cue] + b_slow * observed
        participants.append(
            {
                "participant_id": participant_id,
                "split": "development" if participant_id < DEV_PARTICIPANTS else "held_out",
                "params": list(params),
                "cues": cues,
                "rotations": rotations,
                "noise": [round(value, 12) for value in noise],
                "observed_errors": [round(value, 12) for value in observed_errors],
                "true_adaptation": [round(value, 12) for value in true_adaptation],
            }
        )
    return participants


def model_predict(participant: dict, params: tuple[float, ...] | list[float], contextual: bool) -> list[float]:
    a_fast, b_fast, a_slow, b_slow = params
    if contextual:
        x_fast = {"A": 0.0, "B": 0.0}
        x_slow = {"A": 0.0, "B": 0.0}
    else:
        shared_fast = 0.0
        shared_slow = 0.0
    predictions = []
    for index in range(len(participant["cues"])):
        cue = participant["cues"][index]
        rotation = participant["rotations"][index]
        if contextual:
            adaptation = x_fast[cue] + x_slow[cue]
        else:
            adaptation = shared_fast + shared_slow
        predictions.append(rotation - adaptation)
        error = participant["observed_errors"][index]
        if contextual:
            x_fast[cue] = a_fast * x_fast[cue] + b_fast * error
            x_slow[cue] = a_slow * x_slow[cue] + b_slow * error
        else:
            shared_fast = a_fast * shared_fast + b_fast * error
            shared_slow = a_slow * shared_slow + b_slow * error
    return predictions


def fit_model(participants: list[dict], contextual: bool) -> dict:
    best: tuple[float, tuple[float, ...]] | None = None
    for a_fast in PARAM_GRID[0]:
        for b_fast in PARAM_GRID[1]:
            for a_slow in PARAM_GRID[2]:
                for b_slow in PARAM_GRID[3]:
                    params = (a_fast, b_fast, a_slow, b_slow)
                    squared = 0.0
                    count = 0
                    for participant in participants:
                        predictions = model_predict(participant, params, contextual)
                        for predicted, observed in zip(predictions, participant["observed_errors"]):
                            squared += (predicted - observed) ** 2
                            count += 1
                    mse = squared / count
                    if best is None or mse < best[0]:
                        best = (mse, params)
    assert best is not None
    return {
        "contextual": contextual,
        "params": list(best[1]),
        "param_dict": {name: best[1][index] for index, name in enumerate(PARAM_NAMES)},
        "development_mse": round(best[0], 9),
    }


def half_recovery_trial(error_series: list[float], start_index: int = WASHOUT_START_INDEX) -> int:
    initial = abs(error_series[start_index])
    if initial <= 1e-9:
        return 0
    for offset in range(WASHOUT_START_INDEX, len(error_series)):
        if abs(error_series[start_index + offset - WASHOUT_START_INDEX]) <= 0.5 * initial:
            return offset - start_index
    return len(error_series) - start_index


def recovery_half_life(error_series: list[float], start_index: int = WASHOUT_START_INDEX) -> int:
    initial = abs(error_series[start_index])
    if initial <= 1e-9:
        return 0
    for offset in range(0, len(error_series) - start_index):
        if abs(error_series[start_index + offset]) <= 0.5 * initial:
            return offset
    return len(error_series) - start_index


def evaluate_model(participants: list[dict], params: tuple[float, ...] | list[float], contextual: bool) -> dict:
    all_squared = []
    switch_squared = []
    aftereffect_errors = []
    predicted_aftereffects = []
    observed_aftereffects = []
    washout_abs_errors = []
    half_life_differences = []
    observed_half_lives = []
    predicted_half_lives = []
    for participant in participants:
        predictions = model_predict(participant, params, contextual)
        observed = participant["observed_errors"]
        cues = participant["cues"]
        for index, (predicted, actual) in enumerate(zip(predictions, observed)):
            all_squared.append((predicted - actual) ** 2)
            if index > 0 and cues[index] != cues[index - 1]:
                switch_squared.append((predicted - actual) ** 2)
        predicted_aftereffects.append(predictions[WASHOUT_START_INDEX])
        observed_aftereffects.append(observed[WASHOUT_START_INDEX])
        aftereffect_errors.append(abs(predictions[WASHOUT_START_INDEX] - observed[WASHOUT_START_INDEX]))
        washout_abs_errors.extend(
            abs(predictions[index] - observed[index])
            for index in range(WASHOUT_START_INDEX, len(observed))
        )
        pred_half = recovery_half_life(predictions)
        obs_half = recovery_half_life(observed)
        predicted_half_lives.append(pred_half)
        observed_half_lives.append(obs_half)
        half_life_differences.append(abs(pred_half - obs_half))
    return {
        "contextual": contextual,
        "participants": len(participants),
        "held_out_mse": round(statistics.fmean(all_squared), 9),
        "switch_trial_mse": round(statistics.fmean(switch_squared), 9),
        "aftereffect_abs_error": round(statistics.fmean(aftereffect_errors), 9),
        "mean_predicted_aftereffect": round(statistics.fmean(predicted_aftereffects), 9),
        "mean_observed_aftereffect": round(statistics.fmean(observed_aftereffects), 9),
        "washout_mae": round(statistics.fmean(washout_abs_errors), 9),
        "half_life_abs_error_trials": round(statistics.fmean(half_life_differences), 9),
        "mean_predicted_half_life_trials": round(statistics.fmean(predicted_half_lives), 9),
        "mean_observed_half_life_trials": round(statistics.fmean(observed_half_lives), 9),
    }


def known_recovery_curve() -> dict:
    """Single-context rotation step with pinned two-rate parameters; independent check of both models."""
    trials = 30
    rotations = [0.0] * 5 + [30.0] * 15 + [0.0] * 10
    cues = ["A"] * trials
    a_fast, b_fast, a_slow, b_slow = TRUE_PARAMS
    x_fast = 0.0
    x_slow = 0.0
    reference_errors = []
    for rotation in rotations:
        adaptation = x_fast + x_slow
        error = rotation - adaptation
        reference_errors.append(error)
        x_fast = a_fast * x_fast + b_fast * error
        x_slow = a_slow * x_slow + b_slow * error
    participant = {
        "participant_id": 0,
        "split": "known",
        "cues": cues,
        "rotations": rotations,
        "observed_errors": reference_errors,
        "noise": [0.0] * trials,
    }
    two_rate_pred = model_predict(participant, TRUE_PARAMS, False)
    contextual_pred = model_predict(participant, TRUE_PARAMS, True)
    max_diff_two = max(abs(a - b) for a, b in zip(two_rate_pred, reference_errors))
    max_diff_contextual = max(abs(a - b) for a, b in zip(contextual_pred, reference_errors))
    washout_start = 20
    first_washout_error = reference_errors[washout_start]
    half_life = recovery_half_life(reference_errors, washout_start)
    criterion = (
        abs(first_washout_error) >= RECOVERY_AFTEREFFECT_THRESHOLD
        and half_life <= RECOVERY_HALF_LIFE_LIMIT
    )
    return {
        "schedule": {
            "trials": trials,
            "baseline_trials": 5,
            "rotation_deg": 30.0,
            "perturbation_trials": 15,
            "washout_start_index": washout_start,
            "cues": cues,
            "rotations": rotations,
            "params": list(TRUE_PARAMS),
        },
        "reference_errors": [round(value, 9) for value in reference_errors],
        "first_washout_error": round(first_washout_error, 9),
        "first_washout_abs_error": round(abs(first_washout_error), 9),
        "half_recovery_trials": half_life,
        "two_rate_max_abs_diff": max_diff_two,
        "contextual_max_abs_diff": max_diff_contextual,
        "checks": {
            "two_rate_reproduces_reference": max_diff_two < 1e-9,
            "contextual_reproduces_reference": max_diff_contextual < 1e-9,
            "aftereffect_threshold_met": abs(first_washout_error) >= RECOVERY_AFTEREFFECT_THRESHOLD,
            "half_life_limit_met": half_life <= RECOVERY_HALF_LIFE_LIMIT,
            "preregistered_recovery_criterion_met": criterion,
            "known_recovery_curve_reproduced": max_diff_two < 1e-9 and max_diff_contextual < 1e-9,
        },
    }


def simulate_calibration(
    participants: list[dict],
    population_params: tuple[float, ...] | list[float],
    policy: str,
    budget: int = CALIBRATION_BUDGET,
) -> dict:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy}")
    a_fast, b_fast, a_slow, b_slow = population_params
    participant_mses = []
    report_counts = []
    reported_trials = []
    for participant in participants:
        x_fast = {"A": 0.0, "B": 0.0}
        x_slow = {"A": 0.0, "B": 0.0}
        squared = 0.0
        count = 0
        reports = 0
        cooldown = 0
        trials_reported = []
        for index in range(TRIALS):
            cue = participant["cues"][index]
            rotation = participant["rotations"][index]
            predicted = rotation - (x_fast[cue] + x_slow[cue])
            observed = participant["observed_errors"][index]
            calibrate = False
            if 9 <= index <= 44 and reports < budget:
                if policy == "fixed_schedule" and index in CALIBRATION_FIXED_TRIALS:
                    calibrate = True
                elif (
                    policy == "active_large_error"
                    and abs(predicted) >= CALIBRATION_THRESHOLD
                    and cooldown <= 0
                ):
                    calibrate = True
            if calibrate:
                reports += 1
                trials_reported.append(index + 1)
                cooldown = CALIBRATION_COOLDOWN
                x_fast[cue] = participant["true_adaptation"][index] - x_slow[cue]
            cooldown = max(0, cooldown - 1)
            if index >= BASELINE_TRIALS:
                squared += (predicted - observed) ** 2
                count += 1
            x_fast[cue] = a_fast * x_fast[cue] + b_fast * observed
            x_slow[cue] = a_slow * x_slow[cue] + b_slow * observed
        participant_mses.append(squared / count)
        report_counts.append(reports)
        reported_trials.append(trials_reported)
    return {
        "policy": policy,
        "participants": len(participants),
        "budget_per_participant": budget,
        "post_baseline_mse": round(statistics.fmean(participant_mses), 9),
        "mean_reports_used": round(statistics.fmean(report_counts), 9),
        "max_reports_used": max(report_counts),
        "reports_by_participant": report_counts,
        "reported_trials_by_participant": reported_trials,
    }
