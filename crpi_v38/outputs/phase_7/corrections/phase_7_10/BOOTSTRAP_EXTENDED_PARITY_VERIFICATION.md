# BOOTSTRAP_EXTENDED_PARITY_VERIFICATION.md — Phase 7.10.8 Extended Parity Report

**Finding Addressed:** `P7-R08` (Extension from `2` Replicate Parity Checks to `10` Deterministic Stress Replicates)  
**Verification Runner:** [run_phase7_10_8_bootstrap_extended_parity.py](../../../research/phase_7/corrections/run_phase7_10_8_bootstrap_extended_parity.py)  
**Backing Data:** [BOOTSTRAP_EXTENDED_PARITY_RESULTS.csv](BOOTSTRAP_EXTENDED_PARITY_RESULTS.csv)

---

## 1. Objective & Stress Regimes Tested

Prior Phase 7.3 verification compared the vectorized baseline-aware + dynamic-role bootstrap engine against the naive full-dataframe reference engine (`run_single_baseline_aware_replicate`) on `2` replicates (`Rep 0` and `Rep 1`). Under `P7-R08`, parity verification was expanded across **`10` deterministic stress replicates** drawn from `B = 1,000` match-level stratified resamples spanning extreme draw multiplicities, minimum/maximum unique match variety, dynamic tactical role switches, and qualification-gate flips:

| Rep ID | Stress Regime Tested | Unique Matches (`/ 826`) | Max Match Multiplicity | Role Switches (Bat / Bowl) | Qualified Count (Bat / Bowl) | Identity / Qual / Rank Mismatches | Max Score Diff (Bat / Bowl) | Status |
|---:|---|---:|---:|---:|---:|---:|---:|:---:|
| **0** | Deterministic seed start (`Rep 0`) | 518 | 5 | 119 / 125 | 137 / 143 | `0 / 0 / 0` | `2.84e-14 / 1.42e-14` | **PASS** |
| **1** | Deterministic seed second (`Rep 1`) | 526 | 6 | 127 / 122 | 126 / 142 | `0 / 0 / 0` | `2.13e-14 / 2.84e-14` | **PASS** |
| **42** | Mid-sequence draw (`Rep 42`) | 525 | 4 | 125 / 107 | 122 / 134 | `0 / 0 / 0` | `2.13e-14 / 2.84e-14` | **PASS** |
| **99** | Mid-sequence draw (`Rep 99`) | 510 | 6 | 131 / 115 | 134 / 141 | `0 / 0 / 0` | `2.13e-14 / 2.13e-14` | **PASS** |
| **129** | Maximum single-match multiplicity (`8x`) | 510 | 8 | 130 / 129 | 127 / 141 | `0 / 0 / 0` | `2.84e-14 / 2.84e-14` | **PASS** |
| **137** | High bowling qualifier entry (`152`) | 543 | 6 | 129 / 108 | 128 / 152 | `0 / 0 / 0` | `4.97e-14 / 2.13e-14` | **PASS** |
| **256** | Low batting/bowling qualification (`121/132`) | 523 | 5 | 134 / 121 | 121 / 132 | `0 / 0 / 0` | `2.84e-14 / 2.84e-14` | **PASS** |
| **512** | Late-sequence draw (`Rep 512`) | 535 | 6 | 114 / 103 | 132 / 149 | `0 / 0 / 0` | `2.13e-14 / 2.13e-14` | **PASS** |
| **738** | Minimum unique matches (`501`, heavy dupes) | 501 | 6 | 147 / 123 | 138 / 151 | `0 / 0 / 0` | `2.13e-14 / 1.42e-14` | **PASS** |
| **992** | Maximum unique matches (`555`) | 555 | 4 | 118 / 109 | 133 / 147 | `0 / 0 / 0` | `2.13e-14 / 2.13e-14` | **PASS** |

---

## 2. Verification Verdict

- **10 / 10 Stress Replicates (`100%`):** Exact **`0`** mismatches in active candidate identities, qualification masks, and qualified ordinal rankings; maximum floating-point deviation **`4.97e-14`** across Batting (`1e-12` tolerance) and **`2.84e-14`** across Bowling (`1e-12` tolerance) over dynamic-role and hierarchical baseline refits.
- Complemented by fast `@pytest.mark.synthetic_ci` Tier 2 bootstrap mini-resample parity verification on clean-room synthetic data (`test_phase7_synthetic_ci.py`).
