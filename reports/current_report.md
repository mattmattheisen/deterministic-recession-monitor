# Deterministic U.S. Recession Monitor

**As of:** 2026-12-12  
**Ruleset:** `0.1.1-provisional`  
**Overall state:** **ORANGE**
**Alert required:** **NO** (NO_MATERIAL_ESCALATION)

## Layer states

| Layer | State |
|---|---|
| Labor | ELEVATED |
| Activity | ELEVATED |
| Credit | NORMAL |
| Forward | ELEVATED |
| Shock | NORMAL |

## Selected current metrics

| Metric | Reading |
|---|---:|
| Sahm Rule | -0.03 pp |
| Three-month average payroll change | 46.0 thousand |
| Initial-claims rise from 52-week low | 0.0% |
| Contracting core activity series | 2 of 4 |
| CFNAI-MA3 | -0.05 |
| Baa-Treasury spread | 1.56% |
| High-yield OAS | 3.76% |
| NFCI | -0.422 |
| Permits, year over year | -12.5% |
| Housing starts, year over year | -5.0% |
| Oil, three-month change | -13.3% |

## Yield-curve decomposition

- Pattern: **FLATTENING**
- 10y-3m spread: 0.51%
- 20-trading-day spread change: -0.27 percentage points
- 20-trading-day 10-year change: -0.17 percentage points
- 20-trading-day 3-month change: 0.04 percentage points

The curve classification is contextual. It cannot independently elevate the overall state to Orange or Red. No positive spread level, including +1.0%, is itself a trigger.

## Data quality

All required live series are within their configured freshness windows.

`release_date` remains null unless it is supplied by an authoritative machine-readable source. Raw payloads are retained and SHA-256 hashed.

## Interpretation boundary

This output is a deterministic economic-state classification. It does not automatically prescribe a portfolio allocation or trade.
