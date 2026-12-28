# Deterministic U.S. Recession Monitor

**As of:** 2026-12-28  
**Ruleset:** `0.1.1-provisional`  
**Overall state:** **YELLOW**
**Alert required:** **NO** (NO_MATERIAL_ESCALATION)

## Layer states

| Layer | State |
|---|---|
| Labor | ELEVATED |
| Activity | NORMAL |
| Credit | NORMAL |
| Forward | ELEVATED |
| Shock | NORMAL |

## Selected current metrics

| Metric | Reading |
|---|---:|
| Sahm Rule | -0.03 pp |
| Three-month average payroll change | 46.0 thousand |
| Initial-claims rise from 52-week low | 0.0% |
| Contracting core activity series | 1 of 4 |
| CFNAI-MA3 | -0.05 |
| Baa-Treasury spread | 1.58% |
| High-yield OAS | 3.55% |
| NFCI | -0.438 |
| Permits, year over year | -18.1% |
| Housing starts, year over year | -13.6% |
| Oil, three-month change | -10.8% |

## Yield-curve decomposition

- Pattern: **STABLE**
- 10y-3m spread: 0.54%
- 20-trading-day spread change: -0.05 percentage points
- 20-trading-day 10-year change: 0.10 percentage points
- 20-trading-day 3-month change: 0.11 percentage points

The curve classification is contextual. It cannot independently elevate the overall state to Orange or Red. No positive spread level, including +1.0%, is itself a trigger.

## Data quality

All required live series are within their configured freshness windows.

`release_date` remains null unless it is supplied by an authoritative machine-readable source. Raw payloads are retained and SHA-256 hashed.

## Interpretation boundary

This output is a deterministic economic-state classification. It does not automatically prescribe a portfolio allocation or trade.
