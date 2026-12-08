# Recession Watch HMM specification

Version `0.1.0-research`. Locked December 8, 2026, under the user’s conditional approval. Any later change to the
specification requires a new version and a fresh holdout. Before implementation
and before and after the evaluation, verify the active ruleset against
`b5fd2b13dee9332a490b229090cd9fedcd72eccb`. Stop and ask if it has changed.

## Inputs and fit

- Use a monthly vector of the pinned engine's unemployment rise above its
  trailing 12-month minimum (UNRATE), inverted CFNAI-MA3 (CFNAIMA3), and
  monthly Baa–Treasury spread (BAA10YM). Standardize each feature using the expanding
  training window only. Positive values on every dimension represent stress.
- Use a Gaussian HMM with state-specific means and diagonal variances. Compare
  two and three states by BIC on the first 120 consecutive eligible monthly
  vectors, choose the lower BIC, and resolve an exact tie in favor of two.
  Freeze that state count before progressing to the evaluation window.
- Use diagonal Gaussian EM with ten seeded initializations per candidate and
  refit, up to 200 iterations per restart, tolerance 0.001, and a variance
  floor of 0.001. Use seed 1729 with deterministic restart ordering and retain the
  converged fit with the highest log-likelihood, breaking exact ties by restart
  order. Log the seed, number of restarts attempted, winning likelihood,
  selected state count and dependency versions. Require identical offline
  output given the same inputs and pinned dependencies.
- Rank states by the mean of their three standardized stress-oriented emission
  means. Break a tie by higher average emission variance. If the highest state
  is still tied, return UNKNOWN. Use its forward-filtered probability only.
  Map p < 0.70 to GREEN, 0.70 ≤ p < 0.90 to ORANGE, and p ≥ 0.90 to RED.
  These colors belong to the HMM field. They carry zero decision weight.

## Evaluation and freshness

- Start evaluation after the 120-month warm-up. At each date, refit on eligible
  observations through the prior date and forward-filter the current vector
  under that fit. Retain the expanding history and its calendar gaps as
  separate consecutive training segments. Missing months are never emissions
  and never outputs with probabilities. An invalid fit yields UNKNOWN.
- For live output, cut inputs at the available as-of timestamp. Apply the
  pinned registry freshness limits of 75 days for UNRATE, 85 for CFNAIMA3
  and an add-on-only limit of 85 days for monthly BAA10YM. Missing or stale required inputs, or missing required
  observations for a feature, yield UNKNOWN in `hmm_corroboration`.
  No imputation or carry-forward. Store the model version and baseline commit
  in that field. Preserve the existing rules, tests, archive and alert logic.
- Historical evaluation uses pinned FRED values, which can be revised. Use
  completed observation months, with all three monthly inputs
  lagged one calendar month as a fixed availability convention. Apply the
  freshness limits to source observation dates as of each month-end. Exact
  historical release timestamps and revisions are unavailable in this backtest.
  Label the output revised-FRED pseudo-real-time and disclose the convention.
- Use the pinned validator on the same dates for the HMM, rerun deterministic
  baseline, curve alone, Sahm alone and always-negative baseline. Start each
  at the first eligible evaluation date after warm-up. Compare on common
  evaluable dates, report excluded dates and their causes, and apply the
  existing right-censoring rules. Use Orange/Red for the deterministic baseline,
  three consecutive negative monthly T10Y3M readings for curve alone, and
  SAHMREALTIME ≥ 0.50 for Sahm alone. The always-negative baseline stays Green.
- Report monthly precision, recall and specificity against the existing
  12-month target. Use the pinned 6-month cooldown and 18-month alert-episode
  forecast window for every model. Expose the existing false-positive alert
  episode count and show raw transitions into Orange/Red separately, unscored.
- Report lead/lag for each recession using the pinned 18-month lookback and
  6-month post-onset detection window, clipped at the previous recession end
  when applicable. Lead/lag equals NBER recession-start month minus first
  qualifying alert month. Positive means the alert came before the NBER
  recession onset, zero means the same month, and negative means after.
  The validator uses the first recession month in USREC as its reference.
- Show coverage and the episode-by-episode comparison. The baseline's full run
  has eight eligible recessions. The common evaluation window can have fewer.
  Recommend keeping the add-on off if any claimed gain depends on one or two
  episodes, or if it adds no corroborating value over the deterministic rules.
  No new triggers or independent decision weight.

## Corroboration test

Among common, target-observable deterministic Orange/Red months, compare
precision for HMM probability at least 0.70 versus below 0.70, using the
pinned validator’s monthly target. Exclude UNKNOWN and report coverage and
group counts. A tie, lower precision, or an empty comparison group keeps the
add-on off. Recompute the difference after removing the target-positive
months attributable to each recession episode in turn, and again omitting
all months attributable to the exploratory 2020 episode. For a favorable
interpretation, the lift must remain positive after each omission and the
confirmed group must contain target-positive months from at least three
distinct episodes outside 2020. All historical evidence remains retrospective.

## Research log

**Coverage decision before fitting.** The pinned daily BAA10Y file starts on
1986-01-02. FRED monthly BAA10YM starts in April 1953. Adopt the monthly series
for the add-on only, which leaves CFNAI-MA3 (May 1967) as the binding start.
This choice was influenced by calendar coverage and the need for more distinct
recession episodes. The 2020 episode was previously examined. The comparison
must report the observed post-warm-up episode count.

**Exploratory, pre-specification.** The earlier monthly single-cutoff fit used
data through 2019 and identified stress in March through June 2020, alongside
existing Red readings. Its output was reviewed before writing this document.
The three macro inputs were carried over from that draft, so input continuity
was influenced by it. The vector emission model, BIC selection rule, 120-month
warm-up and 0.70/0.90 thresholds were specified here without trialing them on
walk-forward results. Treat historical dates already reviewed as exploratory
exposure and require a prospectively frozen holdout for confirmatory claims.

**Baseline rerun.** On December 8, 2026, the pinned offline validator reported
65.22% precision, 58.33% recall, 89.33% specificity, 3 false-positive alert
episodes and 28 raw transitions over its original scope. It detected 8 of 8
eligible recessions. These figures established provenance and will be rerun
and reported on the common evaluation window for comparison.
