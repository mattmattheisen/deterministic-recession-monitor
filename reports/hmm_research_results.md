# Recession HMM 0.1.0-research results

Keep the add-on off. In the locked corroboration comparison, HMM-confirmed baseline alert months were less precise.

| Deterministic Orange/Red months | Target-positive months | Total | Precision |
|---|---:|---:|---:|
| Confirmed | 41 | 82 | 50.00% |
| Unconfirmed | 23 | 31 | 74.19% |

The lift was -24.19 percentage points. Excluding the previously inspected 2020 episode and its target window gave -23.03 points. Every leave-one-episode-out result was negative.

## Common-window comparison

| Model | Precision | Recall | Specificity | False-positive alert episodes | Raw Orange/Red transitions |
|---|---:|---:|---:|---:|---:|
| Deterministic 0.1.1 | 56.64% | 68.82% | 88.31% | 2 | 18 |
| HMM | 36.94% | 44.09% | 83.29% | 0 | 5 |
| Curve alone | 28.21% | 11.83% | 93.32% | 1 | 6 |
| Sahm alone | 36.36% | 38.71% | 84.96% | 0 | 6 |
| Always negative | Undefined | 0.00% | 100.00% | 0 | 0 |

Raw transitions are descriptive. The alert-episode count uses the pinned 6-month cooldown and 18-month forecast window. Monthly classification uses the pinned 12-month target.

## Lead and lag in months

| NBER onset in USREC | Deterministic 0.1.1 | HMM | Curve alone | Sahm alone | Always negative |
|---|---:|---:|---:|---:|---:|
| 1990-08-31 | +16 | -3 | +13 | -3 | Miss |
| 2001-04-30 | +8 | +0 | +7 | -2 | Miss |
| 2008-01-31 | +5 | +0 | +16 | -3 | Miss |
| 2020-03-31 | +3 | -1 | +8 | -1 | Miss |

Positive means the first alert preceded NBER recession onset. The common window opens during the 1981–82 recession. The unchanged validator treats its first retained month as an onset and returns 0 for the deterministic and HMM signals. Treat that row as a left-censored episode with unavailable onset lead time.

## Coverage and provenance

* Monthly BAA10YM starts in April 1953. CFNAI-MA3 determines the first feature vector in June 1967. Warm-up ends in May 1977 and the HMM-only evaluation spans six recession onsets, including the previously inspected 2020 episode.
* Requiring all four benchmarks gives 524 common months from 1982-03-31 through 2025-10-31. Three monthly T10Y3M observations first become available in March 1982, leaving four fully observed onsets and one left-censored episode. The monthly forecast tests score 512 months through 2024-10-31.
* Training-only BIC selected 3 states. Two-state BIC was 700.91 and three-state BIC was 623.58. Seed 1729 and ten restarts per fit were used.
* Baseline: `b5fd2b13dee9332a490b229090cd9fedcd72eccb`. Credit input SHA-256: `0323e688faf65f82486e7e26613e14223e8d0a123eb9a3734a67d9d879ccb38b`.
* Historical figures use revised FRED data with the availability convention in the locked specification.
