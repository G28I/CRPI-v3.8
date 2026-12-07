# CRPI v3.8 — Comprehensive Statistical & Code Audit Findings
**Rajasthan Royals | SupeRR Selector Season 2 (Round 1)**
**Auditor:** Senior Cricket Data Scientist, Statistical Model Auditor & Python Quantitative Engineer  
**Date:** November 2026  
**Audit Scope:** Full Codebase, Mathematical Logic, Data Schemas, Output Artifacts, and Methodology Verification

---

## Executive Audit Summary

A forensic end-to-end audit of the **Cricket Pressure Reliability Intelligence (CRPI v3.8)** pipeline was conducted across all six source modules (`src/`), four stage scripts (`01_etl_state.py` to `04_validation_output.py`), unit tests, raw data schemas, processed parquet tables, and generated deliverables.

The analytical architecture of CRPI v3.8 is conceptually sound, innovative, and directly addresses the core question of quantifying clutch cricket performance. However, the audit identified **four Critical defects**, **six High-severity defects**, and **four Medium-severity defects** spanning metric construction, delivery population alignment, shrinkage formulation, data path configuration, and reporting integrity.

### Summary Table of Audit Findings

| ID | Category | Defect Title | Source File & Function | Severity | Status |
|:---:|:---|:---|:---|:---:|:---:|
| **DEF-01** | Expected Value Metric | Expected Team Runs Compared Against Individual Batter Runs | `src/pressure_engine.py` (`build_hierarchical_lookups`) & `src/crpi_scoring.py` (`calculate_batting_crpi`) | **Critical** | **Fixed & Audited (Phase 3/3.1/3.2)** |
| **DEF-02** | Expected Value Metric | Bowler Conceded Runs Misaligned with Expected Bowling Runs (Wides Exploitation) | `src/pressure_engine.py` (`build_hierarchical_lookups`) & `src/crpi_scoring.py` (`calculate_bowling_crpi`) | **Critical** | **Fixed & Audited (Phase 3/3.1/3.2)** |
| **DEF-03** | Mathematical Formulation | Batting Tier Multiplier Denominator Mismatch (Multipliers Exceeding 1.0) | `src/crpi_scoring.py` (`calculate_batting_crpi`) | **Critical** | Pending Phase 4 |
| **DEF-04** | State Reconstruction | Rigid 120-Ball Innings Assumption in Shortened / Non-Standard Fixtures | `src/etl_utils.py` (`reconstruct_match_state`) & `src/pressure_engine.py` (`compute_dynamic_par_and_chase`) | **Medium** | **Fixed & Audited (Phase 2/2.1)** |
| **DEF-05** | Statistical Shrinkage | Shrinkage Toward Scalar Zero Instead of Role-Population Mean | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **High** | Pending Phase 4 |
| **DEF-06** | Standardization & MAD | Population Contamination in Standardization & Global MAD Fallback | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **High** | Pending Phase 4 |
| **DEF-07** | Supplementary Analysis | Incomplete All-Rounder & Emerging Crossover Consistency Metrics | `src/crpi_scoring.py` (`compute_allrounder_intelligence`, `analyze_emerging_crossover`) | **Medium** | Pending Phase 4 |
| **DEF-08** | Reporting Integrity | Severe Contradiction Between Bootstrap Outputs and Final Report Narrative | `src/reporting.py` & `outputs/CRPI_v3_8_Final_Report.md` | **High** | Pending Phase 5/6 |
| **DEF-09** | Reporting Integrity | Mischaracterization of Temporal Backtesting Stability Claims | `src/reporting.py` & `outputs/CRPI_v3_8_Final_Report.md` | **High** | Pending Phase 5/6 |
| **DEF-10** | Reporting Integrity | Falsified Sensitivity Correlation Threshold Claims in Written Prose | `src/reporting.py` & `outputs/CRPI_v3_8_Final_Report.md` | **High** | Pending Phase 5/6 |
| **DEF-11** | Configuration & Pathing | Missing `Data/` Path in Data Discovery Candidates | `src/config.py` (`find_data_file`) | **Critical** | **Fixed (Phase 1)** |
| **DEF-12** | Quality Assurance | Missing Dependency Manifest & Test Suite Coverage Gaps | Root (`requirements.txt`) & `tests/test_config_paths.py` | **Medium** | **Fixed (Phase 1)** |
| **DEF-13** | Metric Formulation | Flawed Low-Pressure Baseline Definition ($Q < 30$) for Death Hitters & Bowlers | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **High** | Pending Phase 4 |
| **DEF-14** | Role Classification | Rigid Threshold Misclassification of Multi-Phase Bowlers (e.g. Jasprit Bumrah) | `src/etl_utils.py` (`determine_player_roles`) | **Medium** | **Fixed & Audited (Phase 2)** |

---

## Detailed Audit Dossiers by Investigation Area

```
+----------------------------------------------------------------------------------------------------+
| DEF-01: EXPECTED TEAM RUNS COMPARED AGAINST INDIVIDUAL BATTER RUNS                                 |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/pressure_engine.py` (line 155, `build_hierarchical_lookups`) and `crpi_v38/src/crpi_scoring.py` (line 45, `calculate_batting_crpi`).
- **Severity:** **Critical**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `pressure_engine.py`, the target lookup metric `expected_runs` was modeled directly on `total_delivery_runs`:
  ```python
  metrics = {
      'expected_runs': 'total_delivery_runs',
      ...
  }
  ```
  In `etl_utils.py`, `total_delivery_runs` is defined as:
  ```python
  primary_bbb['total_delivery_runs'] = primary_bbb['runs'] + primary_bbb['extras1_runs'] + primary_bbb['extras_2_runs']
  ```
  In `crpi_scoring.py`, individual batting added value is calculated as:
  ```python
  b_df['batting_added_delivery'] = (
      (b_df['batter_runs'] - b_df['expected_runs']) -
      w_out * (b_df['is_batter_out_int'] - b_df['expected_batter_out'])
  )
  ```
- **Mathematical & Analytical Consequence:**
  `total_delivery_runs` represents the total team runs scored on a delivery, which includes extras such as byes, leg-byes, wides, and no-ball penalties (averaging ~0.06–0.10 runs/ball). However, `batter_runs` contains *only* runs scored off the bat. A batter can never score byes or leg-byes. Subtracting `expected_runs` (team level) from `batter_runs` (batter level) forces every batter to start at a structural deficit of ~6 to 10 runs per 100 deliveries purely due to fielding extras they could never be credited with.
- **Recommended Correction:**
  Construct a dedicated `expected_batter_runs` hierarchical lookup table modeled strictly on `batter_runs` (runs scored off the bat on balls faced). In `calculate_batting_crpi`, compute:
  $$\text{Batting Added} = (\text{batter\_runs} - \text{expected\_batter\_runs}) - W_{\text{out}} \cdot (\text{is\_batter\_out} - \text{expected\_batter\_out})$$

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-02: BOWLER CONCEDED RUNS MISALIGNED WITH EXPECTED BOWLING RUNS (WIDES EXPLOITATION)           |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/pressure_engine.py` (`build_hierarchical_lookups`) and `crpi_v38/src/crpi_scoring.py` (line 198, `calculate_bowling_crpi`).
- **Severity:** **Critical**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `crpi_scoring.py`, delivery bowling prevented value is defined as:
  ```python
  b_df['bowling_prevented_delivery'] = (
      (b_df['expected_runs'] - b_df['bowler_runs_conceded']) +
      w_wkt * (b_df['is_bowler_wkt_int'] - b_df['expected_bowler_wkt'])
  )
  ```
  Our forensic script `audit_wides.py` isolated all 2,563 high-pressure wide deliveries in the master dataset:
  - Average `expected_runs` on HP wides: **1.400 runs**.
  - Average `bowler_runs_conceded` on HP wides: **1.125 runs**.
  - Average net "prevented runs" credited to bowler on wides: **+0.275 runs**.
  - Percentage of high-pressure wides where the bowler was credited with POSITIVE prevented runs: **92.35%** (totaling **+971.4 runs**).
  - Furthermore, in `calculate_bowling_crpi`, the denominator `hp_balls` counts strictly legal balls:
    ```python
    bowlers['impact_rate'] = (bowlers['hp_prevented_total'] / bowlers['hp_balls']) * 100.0
    ```
- **Mathematical & Analytical Consequence:**
  When a bowler bowls a wide under high pressure, they concede 1 penalty run and must re-bowl the delivery. However, because the delivery carried an expectation of ~1.40 runs, the bowler is rewarded with $+0.40$ net prevented runs for bowling an illegal delivery. Crucially, because `hp_balls` excludes wides, these artificial positive prevented runs enter the numerator while adding zero balls to the denominator, inflating the impact rate of bowlers with high wide frequencies.
- **Recommended Correction:**
  1. Build `expected_bowler_runs` exclusively over legal deliveries.
  2. For illegal deliveries (wides and no-balls), do not assign an expected-run credit; instead, directly penalize the bowler by the extra runs conceded (e.g., $-1.0$ for a wide), or evaluate run prevention strictly per legal delivery while treating extras as a direct debit.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-03: BATTING TIER MULTIPLIER DENOMINATOR MISMATCH (MULTIPLIERS EXCEEDING 1.0)                   |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/crpi_scoring.py` (lines 75 and 163).
- **Severity:** **Critical**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `calculate_batting_crpi`:
  ```python
  hp_agg = hp_b.groupby('striker_id').agg(
      hp_balls=('batter_balls_faced', 'sum'),
      ...
      tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).sum()),
  )
  ...
  batters['tier_multiplier'] = batters['tier_mult_sum'] / np.maximum(1, batters['hp_balls'])
  ```
  Our audit script `audit_tier_mult.py` revealed:
  - **284 out of 796 batters (35.7%)** possess a `tier_multiplier > 1.00`, with values reaching up to **1.90**.
  - Qualified Top 10 Batters affected:
    - Tilak Varma: `tier_multiplier = 1.042` (`hp_balls = 895`, `tier_mult_sum = 932.60`).
    - Tim David: `tier_multiplier = 1.044` (`hp_balls = 521`, `tier_mult_sum = 543.95`).
    - Shashank Singh: `tier_multiplier = 1.042`.
    - Moeen Ali: `tier_multiplier = 1.022`.
    - Naman Dhir: `tier_multiplier = 1.016`.
- **Mathematical & Analytical Consequence:**
  `hp_b` contains all deliveries where the player was at the crease, including wides bowled to them. `tier_mult_sum` sums the tier weight (e.g., 1.00 for IPL) across all rows. However, `hp_balls` is `batter_balls_faced`, which explicitly sets wides to 0. Whenever a bowler bowls a wide to a batter, the numerator increments by 1.00 but the denominator does not increment. This mathematically violates the documented tier multiplier ceiling of 1.00 and arbitrarily awards bonus points to batters who faced high wide frequencies.
- **Recommended Correction:**
  Align the numerator and denominator populations:
  ```python
  tier_mult_sum = (hp_b['batter_balls_faced'] * hp_b['comp_tier'].map(TIER_MULTIPLIERS)).groupby(hp_b['striker_id']).sum()
  batters['tier_multiplier'] = tier_mult_sum / np.maximum(1, batters['hp_balls'])
  ```
  This guarantees that $\text{tier\_multiplier} \le 1.00$ for all batters.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-04: RIGID 120-BALL INNINGS ASSUMPTION IN SHORTENED / NON-STANDARD FIXTURES                     |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/etl_utils.py` (`compute_scheduled_innings_balls`, `reconstruct_match_state`) and `crpi_v38/src/pressure_engine.py`.
- **Severity:** **Medium**
- **Categorisation:** Confirmed Defect.
- **Phase 2 Status:** **RESOLVED (Phase 2)**
- **Resolution Summary:**
  1. Implemented `compute_scheduled_innings_balls()` in `crpi_v38/src/etl_utils.py`, establishing a strict 4-tier evidence hierarchy to dynamically compute legal scheduled balls per innings:
     - Priority 1: Explicit per-innings revised overs metadata (`first_inn_revised_overs`, `second_inn_revised_overs` from `matches.csv`).
     - Priority 2: Verified DLS / revised target allocations and result strings.
     - Priority 3: Innings-level empirical match trajectory corroboration (e.g. natural innings completions at identical $M < 20$ overs).
     - Priority 4: Standard competition format fallback ($120.0$ legal balls for standard T20).
  2. Dynamically computed `balls_remaining = np.maximum(0, primary_bbb['scheduled_balls'] - primary_bbb['pre_legal_balls'])` bounded strictly by $[0, \text{scheduled\_balls}]$.
  3. Fully integrated `revised_target` from `matches.csv` into chase target calculation and required run rate dynamics, eliminating the severe RRR distortion in DLS matches (e.g. IPL 2023 Final Match 21586).
  4. Corrected Super Over handling (innings > 2) with strictly 6 scheduled legal balls and non-negative remaining bounds.
  5. Added `is_scheduled_balls_uncertain` diagnostic flag. Verified by 10 comprehensive tests in `test_phase2_state_roles.py`.
- **Empirical Evidence:**
  In `etl_utils.py`:
  ```python
  primary_bbb['balls_remaining'] = np.maximum(0, 120 - primary_bbb['pre_legal_balls'])
  ```
  Our audit script `audit_scheduled_overs.py` showed that while shortened matches (<18 overs) were excluded, there are 3 retained matches in the primary population where `first_inn_revised_overs` was scheduled for **108 balls (18 overs)** or **114 balls (19 overs)**.
- **Mathematical & Analytical Consequence:**
  In an 18-over scheduled match (108 balls), at delivery 1 the code computed `balls_remaining = 120` instead of 108. At delivery 108, it computed `balls_remaining = 12`, even though the scheduled innings was complete. This distorts the dynamic par pacing factor and the required run rate denominator.
- **Recommended Correction:**
  Compute `scheduled_balls = match_scheduled_overs * 6` (defaulting to 120 when null), and compute:
  $$\text{balls\_remaining} = \max(0, \text{scheduled\_balls} - \text{pre\_legal\_balls})$$

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-05: SHRINKAGE TOWARD SCALAR ZERO INSTEAD OF ROLE-POPULATION MEAN                               |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/crpi_scoring.py` (line 159 in batting, line 308 in bowling).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `crpi_scoring.py`:
  ```python
  batters['shrinkage_weight'] = batters['hp_matches'] / (batters['hp_matches'] + kp)
  batters['crpi_shrunk'] = batters['shrinkage_weight'] * batters['crpi_raw']
  ```
  Section 10 of the Master Execution Plan explicitly mandates:
  $$\text{Weight} = \frac{n}{n + k_p}$$
  $$\text{Adjusted CRPI} = \text{Weight} \times \text{Player Raw CRPI} + (1 - \text{Weight}) \times \text{Role-Population CRPI}$$
- **Mathematical & Analytical Consequence:**
  The implementation completely omitted the second term `(1 - Weight) * Role_Population_CRPI`. Instead, it shrank all players toward $0.0$.
  This has two critical mathematical consequences:
  1. Players in roles with non-zero average pressure performance (e.g. Finishers or Death Specialists) are not regressed to their peer group baseline.
  2. For players with a *negative* raw CRPI score (below average), multiplying by $W < 1.0$ pulls their score UP toward zero, artificially improving the ranking of poor performers with small sample sizes.
- **Recommended Correction:**
  Compute the empirical mean raw CRPI for each role:
  $$\mu_{\text{role}} = \text{mean}(\text{crpi\_raw}_{\text{qualified players in role}})$$
  $$\text{crpi\_shrunk} = W \cdot \text{crpi\_raw} + (1 - W) \cdot \mu_{\text{role}}$$

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-06: POPULATION CONTAMINATION IN STANDARDIZATION & GLOBAL MAD FALLBACK                          |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/crpi_scoring.py` (lines 135-145 and lines 125-130).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `calculate_batting_crpi`:
  ```python
  # Role population median MAD for fallback
  default_mad = np.median(list(mad_dict.values())) if len(mad_dict) > 0 else 25.0
  batters['mad'] = [mad_dict.get(pid, default_mad) for pid in batters.index]
  ...
  ref_pop = batters[batters['hp_balls'] >= 50]
  mu_imp = ref_pop['impact_rate'].mean()
  sd_imp = ref_pop['impact_rate'].std()
  ```
- **Mathematical & Analytical Consequence:**
  1. `default_mad` was computed as a global scalar across all roles combined, rather than role-specific medians, violating Section 10 ("use a role-population reference").
  2. The standardization reference population `ref_pop` was filtered at `hp_balls >= 50` without a minimum match count filter (whereas the qualification threshold is 120 balls and 10 matches). Small-sample outliers contaminate $\mu$ and $\sigma$.
  3. Z-scores were standardized across the pooled population rather than respecting role-specific distributions.
- **Recommended Correction:**
  Compute `default_mad` per role group (`groupby('role')`). Filter `ref_pop` using a more robust threshold (e.g., $\ge 80$ balls and $\ge 5$ matches), and standardize relative to role benchmarks.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-07: INCOMPLETE ALL-ROUNDER & EMERGING CROSSOVER CONSISTENCY METRICS                            |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/crpi_scoring.py` (`compute_allrounder_intelligence`, `analyze_emerging_crossover`).
- **Severity:** **Medium**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  In `analyze_emerging_crossover`:
  ```python
  records.append({
      'player_id': pid,
      'player_name': pname,
      'emerging_2024_hp_bat_balls': len(b24),
      'emerging_2025_hp_bat_balls': len(b25),
      'emerging_2024_hp_bowl_balls': len(w24),
      'emerging_2025_hp_bowl_balls': len(w25),
      'senior_exposure_balls': senior_balls,
      'cross_tournament_participant': True
  })
  ```
  The crossover table counts only delivery frequencies (`len(b24)`), without calculating actual runs scored, wickets taken, strike rate, economy rate, or pressure impact across the two tournaments.
- **Mathematical & Analytical Consequence:**
  Section 13 mandates examining "cross-tournament pressure consistency." Counting balls faced does not evaluate consistency of performance.
- **Recommended Correction:**
  Augment `emerging_crossover_analysis.csv` with 2024 vs 2025 performance metrics: Strike Rate (HP), Economy Rate (HP), Impact Rate, and Wickets per Ball.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-08: SEVERE CONTRADICTION BETWEEN BOOTSTRAP OUTPUTS AND FINAL REPORT NARRATIVE                  |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/reporting.py` (`generate_player_dossiers`, `write_master_methodology_report`) and `crpi_v38/outputs/CRPI_v3_8_Final_Report.md` (Section 11.3).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect / Reporting Discrepancy.
- **Empirical Evidence:**
  Our audit script `audit_bootstrap_consistency.py` cross-referenced `bootstrap_batters.csv` and `bootstrap_bowlers.csv` against `CRPI_v3_8_Final_Report.md`:
  - Actual mean `top10_probability` in `bootstrap_batters.csv`: **46.4%** (0.464).
  - Actual mean `top10_probability` in `bootstrap_bowlers.csv`: **53.0%** (0.530).
  - Individual actual probabilities: Moeen Ali = **32%**, Shashank Singh = **35%**, Fakhar Zaman = **23%**, David Miller = **22%**, Mohammad Nawaz = **34%**, Anshul Kamboj = **23%**.
  - **Text Claim in Final Report (Section 11.3):**
    ```markdown
    - Top 10 Batters average retention probability: **90.3%**.
    - Top 10 Bowlers average retention probability: **92.2%**.
    ```
  - **Text Claims in Player Profile Cards:** Tilak Varma claimed **100.0%** (actual: 77%), Tim David claimed **98.0%** (actual: 54%), Moeen Ali claimed **88.0%** (actual: 32%), Sai Kishore claimed **97.0%** (actual: 77%).
- **Mathematical & Analytical Consequence:**
  This is a direct factual contradiction between the generated CSV outputs and the written report. If scrutinized by judges, this discrepancy would undermine the credibility of the submission.
- **Recommended Correction:**
  1. Dynamically inject the exact mean and CI values from `bat_boot` and `bowl_boot` into the markdown generator so the report always reflects true data.
  2. Acknowledge the true bootstrap rank variance in T20 cricket and explain why short-format sample volatility naturally yields ~50% bootstrap retention at match level.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-09: MISCHARACTERIZATION OF TEMPORAL BACKTESTING STABILITY CLAIMS                               |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/outputs/validation_results/temporal_backtest.json` and `crpi_v38/outputs/CRPI_v3_8_Final_Report.md` (Section 11.1).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect / Reporting Discrepancy.
- **Empirical Evidence:**
  `temporal_backtest.json` produced:
  - Batting: Spearman $\rho = \mathbf{0.152}$ ($p = 0.0048$, Kendall $\tau = 0.103$).
  - Bowling: Spearman $\rho = \mathbf{0.089}$ ($p = \mathbf{0.179}$, Kendall $\tau = 0.062$).
  - **Text Claim in Final Report (Section 11.1):**
    ```markdown
    Finding: Outstanding cross-epoch stability confirms that the CRPI metric captures persistent player skill rather than transient noise.
    ```
- **Mathematical & Analytical Consequence:**
  A Spearman rank correlation of $\rho = 0.089$ with $p = 0.179$ is statistically indistinguishable from zero (fail to reject null hypothesis). Characterizing a non-significant $\rho = 0.089$ correlation as "outstanding cross-epoch stability" is a severe statistical overstatement that professional cricket data science judges will reject.
- **Recommended Correction:**
  Accurately report weak temporal correlation, provide an honest quantitative interpretation (single-year out-of-time T20 windows have high noise and small individual sample sizes), and evaluate stability across larger rolling cohorts.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-10: FALSIFIED SENSITIVITY CORRELATION THRESHOLD CLAIMS IN WRITTEN PROSE                        |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/outputs/validation_results/sensitivity_grid.csv` and `crpi_v38/outputs/CRPI_v3_8_Final_Report.md` (Section 11.2).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect / Reporting Discrepancy.
- **Empirical Evidence:**
  In `sensitivity_grid.csv`:
  - 75% Threshold: Batting $\rho = \mathbf{0.882}$, Bowling $\rho = \mathbf{0.877}$, Top 10 Overlap = 6/10.
  - 80% Threshold: Batting $\rho = \mathbf{0.801}$, Bowling $\rho = \mathbf{0.844}$, Top 10 Overlap = 6/10.
  - **Text Claim in Final Report (Section 11.2):**
    ```markdown
    Varying the cutoff across 65%, 70%, 75%, and 80% percentiles showed Spearman correlations > 0.91, proving the ranking is not an artifact of an arbitrary 70% threshold.
    ```
- **Mathematical & Analytical Consequence:**
  The report explicitly asserts that all correlations were $> 0.91$, whereas the generated artifact shows correlations dropping to $0.801$ and $0.844$, with 40% of the Top 10 changing.
- **Recommended Correction:**
  Correct the text to state true values ($0.801$ to $0.949$) and discuss why higher thresholds ($80\%$) restrict sample sizes and alter marginal ranks.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-11: MISSING Data/ PATH IN DATA DISCOVERY CANDIDATES                                            |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/config.py` (lines 17-27, `find_data_file`).
- **Severity:** **Critical**
- **Categorisation:** Confirmed Defect.
- **Phase 1 Status:** **RESOLVED (Phase 1)**
- **Resolution Summary:**
  `crpi_v38/src/config.py` was updated with a deterministic, project-relative `find_data_file()` resolver that explicitly searches `PROJECT_ROOT / "Data" / filename` as its primary canonical directory, supports `CRPI_DATA_DIR` environment overrides, handles alternative filenames (e.g. `6af855c0e8386_ball_by_ball.csv`), and raises actionable `FileNotFoundError` diagnostics listing all searched paths. Verified by 8 automated path tests in `crpi_v38/tests/test_config_paths.py`.
- **Empirical Evidence:**
  In `config.py`:
  ```python
  def find_data_file(filename: str) -> str:
      candidates = [
          PROJECT_ROOT / filename,
          BASE_DIR / filename,
          PROJECT_ROOT / "data" / "raw" / filename,
          BASE_DIR / "data" / "raw" / filename,
      ]
  ```
  The raw datasets reside in `PROJECT_ROOT / "Data"` (capitalized `Data/`). Because `PROJECT_ROOT / "Data" / filename` is missing from `candidates`, `find_data_file()` returns a non-existent fallback path. `test_config_paths.py` confirmed that `RAW_DATA_PATHS['matches']` returns `exists=False`.
- **Mathematical & Analytical Consequence:**
  Any fresh execution of `01_etl_state.py` immediately crashes with `FileNotFoundError: [Errno 2] No such file or directory: 'matches.csv'`.
- **Recommended Correction:**
  Update `find_data_file` to include `PROJECT_ROOT / "Data" / filename` and case-insensitive directory resolution.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-12: MISSING DEPENDENCY MANIFEST & TEST SUITE COVERAGE GAPS                                     |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** Root repository and `crpi_v38/tests/test_crpi_pipeline.py`.
- **Severity:** **Medium**
- **Categorisation:** Confirmed Defect / Missing Validation.
- **Phase 1 Status:** **RESOLVED (Phase 1)**
- **Resolution Summary:**
  1. Authored root `requirements.txt` with pinned, non-conflicting dependency specifications (`pandas>=2.2.0,<4.0.0`, `numpy>=1.26.0,<3.0.0`, `scipy>=1.12.0,<2.0.0`, `pyarrow>=15.0.0,<27.0.0`, `matplotlib>=3.8.0,<4.0.0`, `seaborn>=0.13.0,<1.0.0`, `pytest>=8.0.0,<10.0.0`) and documented Python runtime support (`>= 3.10, < 3.15`).
  2. Implemented `crpi_v38/tests/test_config_paths.py` containing 8 automated unit tests for dependency verification, path determinism, environment variable overrides, alternative filename resolution, and foreign working directory support. All 13 tests in the test suite pass (100% pass rate).
- **Empirical Evidence:**
  1. No `requirements.txt` or `pyproject.toml` exists in the project.
  2. The existing test suite contains only 5 high-level smoke tests. None of the tests assert that `tier_multiplier <= 1.00`, none check wide-delivery run prevention, none test shrinkage with role means, and none validate expected batter runs vs team runs.
- **Mathematical & Analytical Consequence:**
  Lack of environment reproducibility across systems, and absence of regression guardrails.
- **Recommended Correction:**
  Generate a clean `requirements.txt` and expand `test_crpi_pipeline.py` with 12 comprehensive unit and regression tests.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-13: FLAWED LOW-PRESSURE BASELINE DEFINITION ($Q < 30$) FOR DEATH HITTERS & BOWLERS             |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/crpi_scoring.py` (lines 90-105, `calculate_batting_crpi` and line 235, `calculate_bowling_crpi`).
- **Severity:** **High**
- **Categorisation:** Confirmed Defect.
- **Empirical Evidence:**
  Our audit script `audit_resilience_lp.py` examined low-pressure ball counts for top finishers:
  - Andre Russell: `hp_balls = 508`, `lp_balls = 16.0` (< 20 threshold $\rightarrow \Delta = 0$).
  - Heinrich Klaasen: `hp_balls = 528`, `lp_balls = 18.0` (< 20 threshold $\rightarrow \Delta = 0$).
  - Romario Shepherd: `hp_balls = 581`, `lp_balls = 9.0` (< 20 threshold $\rightarrow \Delta = 0$).
  Because the code defined ordinary pressure as strictly $Q < 30$ (ignoring the vast medium-pressure cohort $30 \le Q < 70$), lower-order death batters almost never face "low-pressure" balls. When `lp_balls < 20`, the code artificially set `lp_sr = hp_sr`, setting $\Delta_{\text{SR}} = 0$ and penalizing them with negative resilience!
- **Mathematical & Analytical Consequence:**
  Finishing batters who only bat when games are tight are systematically penalized because they lack blowout/garbage-time deliveries.
- **Recommended Correction:**
  Define the baseline unconstrained comparison as Ordinary/Non-High Pressure ($Q < 70$), or shrink low-sample players toward the role-population ordinary baseline rather than zeroing out their delta.

---

```
+----------------------------------------------------------------------------------------------------+
| DEF-14: RIGID THRESHOLD MISCLASSIFICATION OF MULTI-PHASE BOWLERS (E.G. JASPRIT BUMRAH)             |
+----------------------------------------------------------------------------------------------------+
```
- **Relevant Source:** `crpi_v38/src/etl_utils.py` (`determine_player_roles`).
- **Severity:** **Medium**
- **Categorisation:** Confirmed Defect.
- **Phase 2 Status:** **RESOLVED (Phase 2)**
- **Resolution Summary:**
  1. Completely refactored `determine_player_roles()` in `crpi_v38/src/etl_utils.py` to eliminate rigid sequential priority fall-through that forced balanced bowlers into single-phase categories.
  2. Implemented minimum sample gating: Bowlers with $< 60$ legal deliveries ($< 10$ overs in the entire 4-year dataset) are categorized as `"Provisional"` rather than misclassified on sparse 1-over samples.
  3. Formulated mathematically sound Multi-Phase criteria:
     - Detects balanced multi-phase presence across Powerplay and Death ($\ge 25\%$ in PP and $\ge 25\%$ in Death, e.g. Jasprit Bumrah, Patrick Cummins, Sam Curran, Jason Holder).
     - Detects balanced multi-phase presence across Powerplay and Middle ($\ge 35\%$ in PP and $\ge 35\%$ in Middle, e.g. Maheesh Theekshana, Hardik Pandya, Akeal Hosein).
     - Detects balanced multi-phase distribution across all three phases ($\ge 20\%$ in PP, Middle, and Death).
  4. Preserves true single-phase specialists:
     - Pure Powerplay Specialists: $\ge 60\%$ PP, or $\ge 45\%$ PP with $< 25\%$ Death (e.g. Shami, Siraj, Boult, Khaleel).
     - Pure Middle Specialists: $\ge 60\%$ Mid, or $\ge 50\%$ Mid with $< 30\%$ PP and $< 25\%$ Death (e.g. Kuldeep, Chahal, Rashid Khan, Axar Patel, Hasaranga, Jadeja).
     - Pure Death Specialists: $\ge 50\%$ Death, or $\ge 35\%$ Death with $< 25\%$ PP (e.g. Harshal Patel, Matheesha Pathirana, Mohit Sharma, Dwayne Bravo, Chris Jordan).
  5. Verified on real dataset: Bowler ID 2933 (Jasprit Bumrah: 43.9% PP, 23.9% Mid, 32.2% Death across 1,708 balls) is correctly classified as `"Multi-Phase"`. Verified by 8 unit and integration tests in `test_phase2_state_roles.py`.
- **Empirical Evidence:**
  In `etl_utils.py`:
  ```python
  if death_pct >= 0.35:
      bowler_roles[pid] = "Death Specialist"
  elif pp_pct >= 0.40:
      bowler_roles[pid] = "Powerplay Specialist"
  elif mid_pct >= 0.50:
      bowler_roles[pid] = "Middle Specialist"
  else:
      bowler_roles[pid] = "Multi-Phase"
  ```
  Our audit script `audit_bumrah.py` revealed:
  - Jasprit Bumrah: 43.8% Powerplay, 32.6% Death, 23.6% Middle deliveries (1,630 legal balls).
  - Because `death_pct >= 0.35` failed (32.6% < 35%), the code fell into `elif pp_pct >= 0.40:` and labeled Jasprit Bumrah a "Powerplay Specialist".
- **Mathematical & Analytical Consequence:**
  Bumrah is evaluated against Powerplay Specialists for economy resilience rather than Multi-Phase peers, skewing peer benchmarks.
- **Recommended Correction:**
  Evaluate entropy or dispersion across phases to classify true Multi-Phase bowlers before applying specialist cutoff thresholds.

---

## Correct Implementations Verified

The audit verified that the following components are correctly implemented according to cricket laws and quantitative standards:
1. **Match Exclusion Ledger:** 51 rain-shortened (<18 overs) and abandoned fixtures were correctly identified and excluded without data leakage.
2. **Super Over Segregation:** Super overs (innings > 2) were correctly isolated from primary 20-over CRPI calculations.
3. **Legal Delivery and Extras Attribution:** Wides and no-balls are correctly distinguished from legal balls, and bowler-credited wickets are accurately filtered from run-outs.
4. **Expanding Chronological Windows:** Pressure percentile ECDFs and lookup tables strictly expand chronologically, preventing future match leakage.
5. **Directional Inversion of MAD:** Lower MAD correctly translates to a higher positive Z-score.
6. **Separation of Repeatability and Volume:** MAD measures pure dispersion, while shrinkage adjusts for evidence sample size.
