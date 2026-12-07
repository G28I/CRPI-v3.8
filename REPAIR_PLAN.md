# CRPI v3.8 — Ordered Pipeline Repair & Alignment Plan
**Rajasthan Royals | SupeRR Selector Season 2 (Round 1)**
**Auditor:** Senior Cricket Data Scientist, Statistical Model Auditor & Python Quantitative Engineer  
**Date:** November 2026  
**Status:** Audit Stage Complete — Ready for Authorized Execution

---

## 1. Repair Philosophy & Architecture

The objective of this repair plan is to systematically correct all identified mathematical, statistical, and engineering defects without altering the foundational philosophy of CRPI v3.8 or violating the strict Round 1 scope guardrails.

```text
+----------------------------------------------------------------------------------------------------+
|                                    SIX-PHASE ORDERED REPAIR ROADMAP                                 |
|                                                                                                    |
|  [ Phase 1 ] Environment, Config & Pathing Resolution (DEF-11, DEF-12)                            |
|       │                                                                                            |
|  [ Phase 2 ] ETL State Reconstruction & Role Engine Fixes (DEF-04, DEF-14)                         |
|       │                                                                                            |
|  [ Phase 3 ] Expected Value Alignment: Batting Runs & Legal Bowling Deliveries (DEF-01, DEF-02)    |
|       │                                                                                            |
|  [ Phase 4 ] CRPI Scoring, Empirical Bayes Role Shrinkage & Tier Normalization (DEF-03, 05, 06, 13)|
|       │                                                                                            |
|  [ Phase 5 ] Statistical Validation, Bootstrap & Narrative Reconciliation (DEF-08, DEF-09, DEF-10)  |
|       │                                                                                            |
|  [ Phase 6 ] End-to-End Pipeline Execution, Comprehensive Test Suite & Sign-Off (DEF-12)          |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Phase-by-Phase Detailed Action Plan

### Phase 1: Environment, Configuration & Path Resolution
**Targets:** `DEF-11` (Critical), `DEF-12` (Medium)  
**Files:** `crpi_v38/src/config.py`, root `requirements.txt`

1. **Fix Data Path Discovery (`crpi_v38/src/config.py`):**
   - Update `find_data_file()` to search `PROJECT_ROOT / "Data" / filename` (capitalized `Data/`), `PROJECT_ROOT / "data" / filename`, and handle case-insensitive path resolution across operating systems.
   - Add automated assertion in `config.py` that raises a descriptive error immediately if any of the 6 core files are not found.
2. **Create Pinned Dependency Manifest (`requirements.txt`):**
   - Pin exact versions verified in the environment:
     ```text
     pandas>=2.2.0
     numpy>=1.26.0
     scipy>=1.12.0
     pyarrow>=15.0.0
     matplotlib>=3.8.0
     seaborn>=0.13.0
     pytest>=8.0.0
     ```
3. **Acceptance Criteria:**
   - `python -c "from crpi_v38.src.config import RAW_DATA_PATHS; assert all(Path(p).exists() for p in RAW_DATA_PATHS.values())"` executes with zero errors.

---

### Phase 2: State Engine & Role Classification Corrections
**Targets:** `DEF-04` (Medium), `DEF-14` (Medium)  
**Files:** `crpi_v38/src/etl_utils.py`, `crpi_v38/src/config.py`, `crpi_v38/tests/test_phase2_state_roles.py`  
**Status:** **COMPLETE & VERIFIED (Phase 2)**

1. **Dynamic Scheduled Balls Calculation (`reconstruct_match_state`):**
   - Implemented `compute_scheduled_innings_balls()` utilizing a 4-tier evidence hierarchy (metadata revised overs, DLS/revised targets, trajectory corroboration, competition fallback).
   - Dynamically computed `balls_remaining = np.maximum(0, scheduled_balls - pre_legal_balls)` bounded strictly by $[0, \text{scheduled\_balls}]$.
   - Handled revised targets from `matches.csv` directly in target and RRR calculations.
   - Super Overs strictly assigned 6 scheduled balls and segregated into `super_overs_df`.
2. **Refine Bowler Role Classification (`determine_player_roles`):**
   - Implemented minimum sample size gating: bowlers with $< 60$ legal deliveries ($< 10$ overs) are classified as `"Provisional"`.
   - Formulated balanced multi-phase detection across (PP & Death $\ge 25\%$, PP & Mid $\ge 35\%$, or all three $\ge 20\%$) before specialist checks.
   - Accurately classified Jasprit Bumrah (43.9% PP, 23.9% Mid, 32.2% Death) and Patrick Cummins as **"Multi-Phase"**.
   - Accurately classified true single-phase specialists (e.g. Harshal Patel, Pathirana as Death Specialists; Shami, Siraj as Powerplay Specialists; Kuldeep, Chahal as Middle Specialists).
3. **Acceptance Criteria & Verification:**
   - 18-over fixtures have `balls_remaining = 108` at ball 1; 19-over fixtures have `balls_remaining = 114`.
   - Jasprit Bumrah is verified as **"Multi-Phase"** both in unit tests and on the real dataset.
   - 18 comprehensive tests in `test_phase2_state_roles.py` passed with 100% pass rate. Total project tests: 31/31 passed.

---

### Phase 3: Expected Value Alignment & Wides Handling
**Targets:** `DEF-01` (Critical), `DEF-02` (Critical)  
**Files:** `crpi_v38/src/pressure_engine.py`, `crpi_v38/02_baselines_pressure.py`, `crpi_v38/tests/test_phase3_expected_baselines.py`  
**Status:** **COMPLETE & VERIFIED (Phase 3)**

1. **Separate Batter-Level, Bowler-Level, and Team-Level Expected Value Tables (`build_hierarchical_lookups`):**
   - Deconstructed the monolithic `expected_runs` into discipline-specific targets:
     - `expected_team_runs`: Modeled on total delivery runs (`total_delivery_runs`) across all deliveries.
     - `expected_batter_runs`: Modeled on `batter_runs` (runs off the bat on balls faced where `extras_type != 'wide'`).
     - `expected_bowler_runs`: Modeled on `bowler_runs_conceded` on **legal deliveries** (`is_legal == True`).
     - `expected_batter_out`: Modeled on `is_batter_out_int` on balls faced.
     - `expected_bowler_wkt`: Modeled on `is_bowler_wkt_int` on legal deliveries.
     - `expected_dot`: Modeled on dot balls on legal deliveries.
     - `expected_runs`: Retained as alias to `expected_team_runs` for backwards compatibility.
2. **Eliminate Artificial Prevented Runs on Illegal Deliveries:**
   - Illegal deliveries (wides and no-balls) receive identically 0.0 expected credit:
     - On a wide delivery, `expected_bowler_runs = 0.0`. Conceding 1 wide run results in:
       $$\text{bowling\_prevented\_runs} = 0.0 - 1.0 = -1.0 \text{ run}$$
     - Multi-run wides (5 wides) debit the bowler $-5.0$ runs.
     - Four hit off a no-ball: batter receives $+4.0$ runs against expected batter runs; bowler concedes 5 runs ($4 + 1$) yielding $-5.0$ prevented runs with 0 expected credit.
     - Byes and leg-byes are fielding extras uncharged to bowler (`bowler_chargeable_runs = 0`).
3. **Acceptance Criteria & Verification:**
   - High-pressure actual vs expected batter runs: Actual = 1.3472 | Expected = 1.3183.
   - High-pressure actual vs expected bowler runs: Actual = 1.3458 | Expected = 1.3167.
   - Zero wides out of 7,500 generate positive prevented credit (max prevented on wides is $-1.00$).
   - 7 unit tests in `test_phase3_expected_baselines.py` passed with 100% pass rate. Total project tests: 46/46 passed in 31.66s.

---

### Phase 4: CRPI Scoring, Role Shrinkage & Tier Calibration
**Targets:** `DEF-03` (Critical), `DEF-05` (High), `DEF-06` (High), `DEF-07` (Medium), `DEF-13` (High)  
**Files:** `crpi_v38/src/crpi_scoring.py`, `crpi_v38/03_crpi_calculator.py`

1. **Fix Batting Tier Multiplier Denominator Mismatch (`calculate_batting_crpi`):**
   - Align the numerator and denominator populations:
     ```python
     tier_mult_sum = (hp_b['batter_balls_faced'] * hp_b['comp_tier'].map(TIER_MULTIPLIERS)).groupby(hp_b['striker_id']).sum()
     batters['tier_multiplier'] = tier_mult_sum / np.maximum(1, batters['hp_balls'])
     ```
   - Assert `(batters['tier_multiplier'] <= 1.0001).all()`.
2. **Implement Full Empirical Bayes Role Shrinkage Formula:**
   - Replace scalar shrinkage toward zero with the complete Section 10 equation:
     ```python
     role_means = qual_df.groupby('role')['crpi_raw'].mean().to_dict()
     batters['role_crpi_mean'] = batters['role'].map(role_means).fillna(0.0)
     batters['crpi_shrunk'] = (
         batters['shrinkage_weight'] * batters['crpi_raw'] +
         (1.0 - batters['shrinkage_weight']) * batters['role_crpi_mean']
     )
     ```
   - Symmetrically apply to `calculate_bowling_crpi`.
3. **Standardization Population & Role-Specific MAD Fallbacks:**
   - Filter `ref_pop` by both balls and match counts ($\ge 80$ HP balls and $\ge 5$ HP matches).
   - Compute `default_mad` per role group (`mad_by_role = match_b.groupby('role')['m_impact_rate'].apply(mad)`), eliminating cross-role contamination.
4. **Resilience Baseline Realignment ($Q < 70$ Ordinary):**
   - Define the unconstrained baseline as Ordinary/Non-High Pressure ($Q < 70$) rather than strictly blowout $Q < 30$, ensuring death specialists (Russell, Klaasen, Shepherd) possess ample baseline deliveries.
   - For players with $< 30$ ordinary balls, shrink their delta toward the role peer mean rather than forcing $\Delta = 0.0$.
5. **Enrich All-Rounder and Emerging Crossover Metrics:**
   - Add pressure Strike Rate, Economy Rate, and Impact differentials to `emerging_crossover_analysis.csv` to genuinely measure cross-tournament consistency.
6. **Acceptance Criteria:**
   - All `tier_multiplier` values are $\le 1.00$.
   - Shrinkage pulls toward role baselines.
   - Finishers have robust resilience baselines without artificial zeroing.

---

### Phase 5: Validation Suite & Narrative Reconciliation
**Targets:** `DEF-08` (High), `DEF-09` (High), `DEF-10` (High)  
**Files:** `crpi_v38/src/validation.py`, `crpi_v38/src/reporting.py`, `crpi_v38/outputs/CRPI_v3_8_Final_Report.md`

1. **Reconcile Match-Level Bootstrap Narrative with Reality:**
   - Dynamically inject the exact mean rank, 90% CI, and retention probabilities from `bootstrap_batters.csv` and `bootstrap_bowlers.csv` into `CRPI_v3_8_Final_Report.md` and player cards.
   - Eliminate fabricated claims of "90.3% average retention" and provide an honest statistical discussion of rank variance in T20 cricket.
2. **Correct Temporal Backtest Interpretation:**
   - Accurately report $\rho = 0.152$ (batting) and $\rho = 0.089$ ($p=0.179$, bowling).
   - Frame the weak correlation in proper cricket context: single-year out-of-time T20 windows have high natural variance and matchup sensitivity.
3. **Reconcile Sensitivity Grid Claims:**
   - Correct the markdown prose to state the actual correlation range ($0.801$ to $0.949$) rather than falsely claiming all were $> 0.91$.
4. **Regenerate Publication Charts:**
   - Re-render `crpi_vs_impact_scatter.png`, `bootstrap_stability.png`, and `sensitivity_correlations.png` reflecting corrected mathematical scores.
5. **Acceptance Criteria:**
   - Zero discrepancies between CSV outputs and report narrative.
   - All player cards reflect exact bootstrap CI numbers.

---

### Phase 6: Automated Testing, Regression Guardrails & Sign-Off
**Targets:** `DEF-12` (Medium)  
**Files:** `crpi_v38/tests/test_crpi_pipeline.py`

1. **Expand Unit Test Suite to 12 Comprehensive Tests:**
   - `test_config_paths_and_resolution`: Confirms all raw files resolve.
   - `test_batter_tier_multiplier_ceiling`: Asserts $\max(\text{tier\_multiplier}) \le 1.00$.
   - `test_wides_negative_prevented_runs`: Asserts wide balls receive negative prevented runs.
   - `test_expected_batter_runs_vs_team_runs`: Asserts batter expected runs exclude team extras.
   - `test_shrinkage_regression_to_role_mean`: Verifies shrinkage pulls toward role mean.
   - `test_scheduled_balls_in_shortened_matches`: Verifies 18-over matches use 108 balls.
   - `test_multi_phase_bowler_classification`: Asserts Bumrah is classified as Multi-Phase.
   - `test_bootstrap_report_numerical_alignment`: Asserts report text matches bootstrap CSVs.
   - `test_sensitivity_report_numerical_alignment`: Asserts report text matches sensitivity CSVs.
   - `test_allrounder_intelligence_bounds`: Validates composite ARI formula.
   - `test_emerging_crossover_metrics_present`: Validates cross-tournament performance fields.
   - `test_top10_qualification_and_monotonicity`: Asserts Top 10 qualification and rank sorting.
2. **Execute Full Pipeline Clean Run:**
   ```bash
   python crpi_v38/01_etl_state.py
   python crpi_v38/02_baselines_pressure.py
   python crpi_v38/03_crpi_calculator.py
   python crpi_v38/04_validation_output.py
   pytest crpi_v38/tests/
   ```
3. **Acceptance Criteria:**
   - 12/12 pytest cases pass cleanly.
   - All output CSVs, JSON profiles, charts, and final report are regenerated, fully aligned, and verifiable.

---

## 3. Risk Assessment & Verification Safeguards

| Risk | Probability | Impact | Mitigation Strategy |
|:---|:---:|:---:|:---|
| **Ranking Instability After Bug Fixes** | High | Medium | Correcting wide ball exploitation and tier inflation will naturally shift marginal ranks; this is mathematically necessary and increases statistical defensibility. |
| **Data Path Regressions on Linux/Windows** | Low | High | Use `pathlib.Path` with case-insensitive globbing to guarantee platform independence. |
| **Under-Populated Role Cells in Shrinkage** | Medium | Low | Use hierarchical fallback to global population mean if a specific role has fewer than 5 qualified players. |
| **Performance Overhead in Hierarchical Lookups** | Low | Low | Vectorize lookups using dictionaries keyed on multi-index tuples; execution time remains under 20 seconds. |
