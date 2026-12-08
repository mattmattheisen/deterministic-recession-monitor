"""Research-only monthly HMM and frozen-baseline evaluation."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
from scipy.special import logsumexp

from .config import load_yaml
from .validation import _future_recession_target, validate_history

METADATA = json.loads(Path(__file__).with_name("hmm_metadata.json").read_text())
AGES = {"UNRATE": 75, "CFNAIMA3": 85, "BAA10YM": 85}
THRESHOLD = 0.70
BASELINE_RULES_SHA256 = "03dd63ea309ebe2d37f943352c89de598e03ff0a621d5d11f8aa866f43e41339"


class FlooredGaussianHMM(GaussianHMM):
    def _do_mstep(self, stats):
        super()._do_mstep(stats)
        self.covars_ = np.maximum(np.diagonal(self.covars_, axis1=1, axis2=2), 0.001)


def load_series(path, name):
    frame = pd.read_csv(path, parse_dates=["observation_date"])
    return frame.set_index("observation_date")[name].sort_index().dropna()


def eligible_features(series, dates):
    # Each historical month-end uses observations from the previous month.
    previous = (dates.to_period("M") - 1).to_timestamp()
    rows = {}
    for name, max_age in AGES.items():
        values = series[name].reindex(previous).to_numpy()
        age = (dates - previous).days
        rows[name] = pd.Series(values, index=dates).where(age <= max_age)
    frame = pd.DataFrame(rows)
    unemployment = frame["UNRATE"]
    trailing_min = unemployment.rolling(12, min_periods=6).min()
    # A historical 12-month window with an internal missing observation is ineligible.
    complete = unemployment.rolling(12).count().eq(12)
    return pd.DataFrame({
        "unemployment_rise": (unemployment - trailing_min).where(complete),
        "negative_activity": -frame["CFNAIMA3"],
        "credit_spread": frame["BAA10YM"],
    })


def fit_model(training, count):
    center, scale = training.mean(), training.std(ddof=0)
    if (scale <= 0).any():
        return None
    x = ((training - center) / scale).to_numpy()
    periods = training.index.to_period("M").asi8
    boundaries = np.flatnonzero(np.diff(periods) != 1) + 1
    lengths = np.diff(np.r_[0, boundaries, len(x)])
    best = None
    for restart in range(METADATA["restarts_per_candidate_fit"]):
        model = FlooredGaussianHMM(
            n_components=count, covariance_type="diag", random_state=METADATA["seed"] + restart,
            n_iter=200, tol=0.001, min_covar=0.001, covars_weight=1, covars_prior=0,
        )
        try:
            model.fit(x, lengths=lengths)
            trace = model.monitor_.history
            if len(trace) < 2 or not -1e-7 <= trace[-1] - trace[-2] < model.tol:
                continue
            likelihood = float(model.score(x, lengths=lengths))
            if np.isfinite(likelihood) and (best is None or likelihood > best[0]):
                best = likelihood, model, center, scale
        except (ValueError, FloatingPointError, np.linalg.LinAlgError):
            continue
    return best


def forward_probability(fit, prefix):
    _, model, center, scale = fit
    means = model.means_
    variance = np.diagonal(model.covars_, axis1=1, axis2=2)
    ranks = [(float(mean.mean()), float(var.mean())) for mean, var in zip(means, variance)]
    highest = max(ranks)
    if ranks.count(highest) != 1:
        return None
    x = ((prefix - center) / scale).to_numpy()
    emission = -0.5 * (np.log(2 * np.pi * variance) + (x[:, None] - means) ** 2 / variance).sum(axis=2)
    with np.errstate(divide="ignore"):
        transition = np.log(model.transmat_)
        posterior = np.log(model.startprob_) + emission[0]
    posterior -= logsumexp(posterior)
    for row in emission[1:]:
        posterior = row + logsumexp(posterior[:, None] + transition, axis=0)
        posterior -= logsumexp(posterior)
    probability = float(np.exp(posterior[ranks.index(highest)]))
    return probability if np.isfinite(probability) else None


def walk_forward(features):
    eligible = features.notna().all(axis=1)
    groups = (~eligible).cumsum()
    group_sizes = eligible.astype(int).groupby(groups).cumsum()
    warmup_end = group_sizes.index[group_sizes.eq(120)][0]
    initial = features.loc[:warmup_end].tail(120)
    candidates = {}
    for k in (2, 3):
        fit = fit_model(initial, k)
        if fit is None:
            raise ValueError(f"No eligible BIC fit for {k} states")
        parameters = (k - 1) + k * (k - 1) + 2 * k * initial.shape[1]
        candidates[k] = {"log_likelihood": fit[0], "bic": -2 * fit[0] + parameters * np.log(len(initial))}
    count = min(candidates, key=lambda k: candidates[k]["bic"])
    results = []
    for day in features.index[features.index > warmup_end]:
        probability, likelihood = None, None
        if eligible.loc[day]:
            training = features.loc[features.index < day].dropna()
            fit = fit_model(training, count)
            if fit is not None:
                prefix = features.loc[(features.index <= day) & groups.eq(groups.loc[day])].dropna()
                likelihood = fit[0]
                probability = forward_probability(fit, prefix)
        state = "UNKNOWN" if probability is None else ("RED" if probability >= .9 else "ORANGE" if probability >= THRESHOLD else "GREEN")
        results.append((day, state, probability, likelihood))
    output = pd.DataFrame(results, columns=["month", "state", "probability", "log_likelihood"]).set_index("month")
    return output, {"warmup_start": str(initial.index[0].date()), "warmup_end": str(warmup_end.date()),
                    "bic_candidates": candidates, "states": count}


def corroboration(monthly, target, episodes):
    confirmed = monthly["probability"].ge(THRESHOLD)
    def score(index):
        counts = {}
        for label, mask in (("confirmed", confirmed), ("unconfirmed", ~confirmed)):
            group = target.loc[index[mask.loc[index]]]
            counts[label] = {"months": len(group), "target_positive": int(group.sum()),
                             "precision": float(group.mean()) if len(group) else None}
        a, b = counts["confirmed"]["precision"], counts["unconfirmed"]["precision"]
        return {**counts, "lift": None if a is None or b is None else a - b}
    full = score(monthly.index)
    omitted, confirmed_non_2020 = {}, []
    for episode, attribution in episodes.items():
        omitted[episode] = score(monthly.index[~attribution.reindex(monthly.index, fill_value=False)])
        if not episode.startswith("2020") and (confirmed & attribution.reindex(monthly.index, fill_value=False)).any():
            confirmed_non_2020.append(episode)
    favorable = (full["lift"] is not None and full["lift"] > 0
                 and all(v["lift"] is not None and v["lift"] > 0 for v in omitted.values())
                 and len(confirmed_non_2020) >= 3)
    return {**full, "omitting_each_episode": omitted,
            "confirmed_non_2020_episodes": confirmed_non_2020, "passes_locked_corroboration_test": favorable}


def compare(signals, history, usrec, rules):
    aligned = history.reindex(signals.index)
    curve = history["curve_spread"]
    curve_ready = curve.rolling(3).count().eq(3).reindex(signals.index).fillna(False)
    curve_positive = curve.lt(0).rolling(3).sum().eq(3).reindex(signals.index).fillna(False)
    usrec = usrec.resample("ME").last()
    horizon = int(rules["validation"]["prediction_horizon_months"])
    observable = usrec.reindex(signals.index).notna()
    usable = (signals["state"].ne("UNKNOWN") & aligned["overall_state"].notna()
              & aligned["overall_state"].ne("UNKNOWN") & aligned["sahm"].notna()
              & curve_ready & observable)
    common = aligned.loc[usable].copy()
    models = {
        "deterministic": common["overall_state"], "hmm": signals.loc[usable, "state"],
        "curve": curve_positive.loc[usable].map({True: "ORANGE", False: "GREEN"}),
        "sahm": common["sahm"].ge(.50).map({True: "ORANGE", False: "GREEN"}),
        "always_negative": "GREEN",
    }
    results = {name: validate_history(common.assign(overall_state=states), usrec, rules)
               for name, states in models.items()}
    outcome = usrec.reindex(common.index)
    target = _future_recession_target(outcome, horizon)
    close = pd.Timestamp(results["deterministic"]["monthly_horizon_classification"]["evaluation_end"])
    alert_dates = common.index[common["overall_state"].isin(["ORANGE", "RED"]) & (common.index <= close)]
    starts = outcome.eq(1) & outcome.shift(1, fill_value=0).eq(0)
    groups = outcome.index.to_series().where(starts).ffill()
    attribution = {}
    for start in outcome.index[starts]:
        active = groups.eq(start) & outcome.eq(1)
        approach = pd.Series((common.index < start) & (common.index + pd.DateOffset(months=horizon) >= start), index=common.index)
        attribution[str(start.date())] = active | approach
    return {"common_dates": len(common), "excluded_dates": [str(x.date()) for x in signals.index[~usable]],
            "models": results, "corroboration": corroboration(signals.loc[alert_dates], target, attribution)}


def state_with_corroboration(snapshot, output, sources, as_of):
    missing_or_stale = []
    for name, max_age in AGES.items():
        known = sources[name].loc[:as_of]
        if known.empty or (as_of - known.index[-1]).days > max_age:
            missing_or_stale.append(name)
    last_completed = as_of.to_period("M").start_time - pd.Timedelta(days=1)
    field = {"version": METADATA["version"], "baseline_commit": METADATA["baseline"]["commit"],
             "data_vintage": METADATA["historical_data_vintage"], "role": METADATA["decision_role"],
             "state": "UNKNOWN", "probability": None, "missing_or_stale": missing_or_stale}
    if not missing_or_stale and last_completed in output.index:
        row = output.loc[last_completed]
        field["state"] = row["state"]
        field["probability"] = None if pd.isna(row["probability"]) else float(row["probability"])
        field["signal_month"] = str(last_completed.date())
    return {**snapshot, "hmm_corroboration": field}


def run(args):
    root = args.project_root
    rules_path = root / "config" / "rules.yaml"
    if hashlib.sha256(rules_path.read_bytes()).hexdigest() != BASELINE_RULES_SHA256:
        raise ValueError("Active baseline rules file differs from the pinned commit")
    pinned_rules = load_yaml(rules_path)
    if pinned_rules["ruleset_version"] != METADATA["baseline"]["ruleset_version"]:
        raise ValueError("Active baseline ruleset changed")
    history = pd.read_csv(root / "outputs" / "indicator_history.csv", parse_dates=["month"], index_col="month")
    raw = root / "data" / "raw"
    credit = args.baa10ym
    sources = {name: load_series(path, name) for name, path in {
        "UNRATE": raw / "UNRATE.csv", "CFNAIMA3": raw / "CFNAIMA3.csv", "BAA10YM": credit,
    }.items()}
    dates = history.index[history.index < pd.Timestamp(args.as_of).to_period("M").start_time]
    features = eligible_features(sources, dates)
    output, diagnostics = walk_forward(features)
    comparison = compare(output, history, load_series(raw / "USREC.csv", "USREC"), pinned_rules)
    import importlib.metadata
    dependencies = {name: importlib.metadata.version(name) for name in ("hmmlearn", "numpy", "pandas", "scipy", "scikit-learn")}
    report = {"metadata": METADATA, "dependency_versions": dependencies,
              "credit_input_sha256": hashlib.sha256(credit.read_bytes()).hexdigest(),
              "fit": diagnostics, **comparison}
    args.output.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output / "filtered.csv", float_format="%.12f")
    (args.output / "evaluation.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    snapshot = json.loads((root / "outputs" / "latest.json").read_text())
    if snapshot["as_of"] != args.as_of:
        raise ValueError("Pinned baseline snapshot date must match the HMM as-of date")
    state = state_with_corroboration(snapshot, output, sources, pd.Timestamp(args.as_of))
    (args.output / "latest.json").write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"fit": diagnostics, "corroboration": comparison["corroboration"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--baa10ym", type=Path, required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())
