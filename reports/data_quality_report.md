# Recession Monitor Data-Quality Report

**As of:** 2026-12-03  
**Registry:** `0.1.1`  

## Source coverage and freshness

| Series | Layer | Coverage | Last observation | Freshness | Retrieval | Observations |
|---|---|---|---|---|---|---:|
| `SAHMREALTIME` | labor | 1959-12-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 802 |
| `UNRATE` | labor | 1959-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 813 |
| `PAYEMS` | labor | 1959-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 814 |
| `IC4WSA` | labor | 1967-01-28 to 2026-11-28 | 2026-11-28 | FRESH | LIVE | 3123 |
| `CCSA` | labor | 1967-01-07 to 2026-11-21 | 2026-11-21 | FRESH | LIVE | 3125 |
| `W875RX1` | activity | 1959-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 814 |
| `PCEC96` | activity | 2007-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 238 |
| `INDPRO` | activity | 1959-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 814 |
| `CMRMTSPL` | activity | 1967-01-01 to 2026-09-01 | 2026-09-01 | FRESH | LIVE | 717 |
| `CFNAIMA3` | activity | 1967-05-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 714 |
| `PERMIT` | forward | 1960-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 802 |
| `HOUST` | forward | 1959-01-01 to 2026-10-01 | 2026-10-01 | FRESH | LIVE | 814 |
| `DGS10` | curve | 1962-01-02 to 2026-12-01 | 2026-12-01 | FRESH | LIVE | 16213 |
| `DGS3MO` | curve | 1981-09-01 to 2026-12-01 | 2026-12-01 | FRESH | LIVE | 11311 |
| `T10Y3M` | curve | 1982-01-04 to 2026-12-02 | 2026-12-02 | FRESH | LIVE | 11231 |
| `BAA10Y` | credit | 1986-01-02 to 2026-12-01 | 2026-12-01 | FRESH | LIVE | 10228 |
| `BAMLH0A0HYM2` | credit | 2023-12-04 to 2026-12-02 | 2026-12-02 | FRESH | LIVE | 786 |
| `NFCI` | credit | 1971-01-08 to 2026-11-27 | 2026-11-27 | FRESH | LIVE | 2917 |
| `STLFSI4` | credit | 1993-12-31 to 2026-11-27 | 2026-11-27 | FRESH | LIVE | 1718 |
| `DRCRELEXFACBS` | credit | 1991-01-01 to 2026-07-01 | 2026-07-01 | FRESH | LIVE | 143 |
| `DFII10` | shock | 2003-01-02 to 2026-12-01 | 2026-12-01 | FRESH | LIVE | 5982 |
| `T10YIE` | shock | 2003-01-02 to 2026-12-02 | 2026-12-02 | FRESH | LIVE | 5983 |
| `DCOILWTICO` | shock | 1986-01-02 to 2026-12-01 | 2026-12-01 | FRESH | LIVE | 9556 |
| `USREC` | validation | 1959-01-01 to 2026-11-01 | 2026-11-01 | FRESH | LIVE | 815 |

## Material findings

- Every downloaded payload is retained unchanged and identified by a SHA-256 hash.
- Duplicate observation dates are deterministically resolved by retaining the last row after numeric parsing.
- Missing values are preserved during ingestion. The live engine excludes stale series using the registry's explicit freshness window.
- `release_date` is null because the FRED observations API payload does not provide authoritative release timestamps.
- `BAMLH0A0HYM2` has limited trailing redistribution history; `BAA10Y` is used as the long-history corporate-credit proxy.
- `PCEC96` begins in 2007, so earlier activity breadth relies on the other available core series and CFNAI.
- Historical validation uses revised observations and is not vintage-correct. This is the largest unresolved methodological limitation.
- A live request failure may use the retained hashed payload only when explicitly enabled. The retrieval is labeled `CACHE_FALLBACK`; observation-age rules still determine freshness and can force `UNKNOWN`.
- Commercial real-estate delinquency is treated as corroboration-only because it is quarterly and lagging; it cannot set or upgrade the credit state.

## Readiness

**Ready for deterministic research use; not ready for decision use.** Live freshness, source identity and reproducibility are controlled. Historical revision leakage remains unresolved.
