# CRPI v3.8 — Methodology-to-Code Mapping & Traceability Matrix
**Rajasthan Royals | SupeRR Selector Season 2 (Round 1)**
**Auditor:** Senior Cricket Data Scientist, Statistical Model Auditor & Python Quantitative Engineer  
**Date:** November 2026

---

## 1. Pipeline Architecture Overview & Traceability

This document maps every mathematical specification from the **CRPI v3.8 Master Execution Plan** directly to its concrete implementation across the project codebase:

```text
[ Raw Data: 6 CSVs ] 
        │
        ▼
[ Stage 01: 01_etl_state.py & etl_utils.py ]
   ├── Schema Verification & Exclusion Ledger (51 matches filtered)
   ├── Delivery Legality & Runs Accounting (Bat vs Bowl vs Extras)
   ├── Cumulative Innings State (pre_runs, pre_wickets, pre_balls)
   └── Player Role Classification (Top/Middle/Finisher; PP/Mid/Death/Multi)
        │
        ▼
[ Stage 02: 02_baselines_pressure.py & pressure_engine.py ]
   ├── Dynamic 1st Innings Par Projections (Venue/Tier Baseline)
   ├── 2nd Innings Chase Difficulty (RRR vs ERR, Wicket Scarcity)
   ├── Expanding Window Percentile Normalization (Q >= 70% High Pressure)
   └── Hierarchical Expected Performance Lookups (Level 0 to Level 3, k=30)
        │
        ▼
[ Stage 03: 03_crpi_calculator.py & crpi_scoring.py ]
   ├── Batting Pressure Impact (60%) & Resilience (20%)
   ├── Bowling Pressure Impact (60%) & Resilience (20%)
   ├── Match-to-Match Dispersion: Inverted MAD (20%)
   ├── Empirical Bayes Shrinkage & Tier Calibration
   ├── Supplementary All-Rounder Intelligence (ARI)
   └── Emerging Competition Crossover Analysis
        │
        ▼
[ Stage 04: 04_validation_output.py, validation.py & reporting.py ]
   ├── Temporal Backtesting (2022–2024 vs 2025–2026)
   ├── Parameter Sensitivity Grid (Weights, Thresholds, k, 2022 Burn-in)
   ├── Match-Level Block Bootstrap (100 Iterations)
   ├── Individual Player Evidence Cards & Red-Team Dossiers
   ├── Publication-Grade Charts
   └── Master Methodology Report (CRPI_v3_8_Final_Report.md)
```

---

## 2. End-to-End Methodology-to-Code Mapping Matrix

| Stage | Methodology Section | Mathematical Specification | Implementation File & Function | Implementation Status | Audit Notes & Deviations |
|:---:|:---|:---|:---|:---:|:---|
| **00** | Sec 3 & Step 0 | Ingest 6 raw CSV files with schema validation | `src/config.py` (`RAW_DATA_PATHS`, `find_data_file`) | **Partially Implemented (Defect DEF-11)** | Candidate paths omitted `PROJECT_ROOT / "Data"`, causing path resolution failure. |
| **01** | Sec 5.1 & 5.2 | Legal delivery accounting: Wides, No-balls, Byes, Legbyes | `src/etl_utils.py` (`reconstruct_match_state`) | **Fully Implemented** | Wides, Oversteps, and other no-balls correctly flagged as illegal; legal balls properly tracked. |
| **01** | Sec 5.3 | Dismissal attribution: Credited wickets vs non-credited | `src/etl_utils.py` (`reconstruct_match_state`) | **Fully Implemented** | Bowler wickets isolated to Caught, Bowled, LBW, Stump, Hit Wicket. Run-outs excluded. |
| **01** | Sec 5.4 | Match exclusions: Shortened (<18 ov), DLS, revised targets | `src/etl_utils.py` (`build_exclusion_ledger`) | **Fully Implemented** | Successfully identified revised overs stored in balls (<108 balls). 51 matches logged in ledger. |
| **01** | Sec 5.4 | Super overs isolated from primary 20-over CRPI | `src/etl_utils.py` (`reconstruct_match_state`) | **Fully Implemented** | Innings > 2 segregated into `super_overs.parquet` (38 deliveries across 6 matches). |
| **01** | Sec 6.1 & 6.2 | Chronological sorting and expanding window indexing | `src/etl_utils.py` (`reconstruct_match_state`) | **Fully Implemented** | Chronologically sorted by `match_date`, `match_id`, `innings`, `overid`, `over_ball_num`. |
| **01** | Sec 8.1 & 11 | Player role classification (Batting & Bowling) | `src/etl_utils.py` (`determine_player_roles`) | **Partially Implemented (Defect DEF-14)** | Rigid phase cutoffs misclassified balanced bowlers like Jasprit Bumrah as Powerplay Specialists. |
| **01** | Sec 7.1 | Continuous pre-delivery match state reconstruction | `src/etl_utils.py` (`reconstruct_match_state`) | **Partially Implemented (Defect DEF-04)** | `balls_remaining` hardcoded to $120 - \text{legal\_balls}$, distorting 18/19-over scheduled matches. |
| **02** | Sec 7.1 | Dynamic Par Projections (1st Innings) | `src/pressure_engine.py` (`compute_dynamic_par_and_chase`) | **Fully Implemented** | Historical venue/tier par deficit combined with remaining runs and wicket scarcity. |
| **02** | Sec 7.2 | Chase Difficulty Evaluation (2nd Innings) | `src/pressure_engine.py` (`compute_dynamic_par_and_chase`) | **Fully Implemented** | Evaluates Required Run Rate relative to Expected Run Rate (ERR), wickets, and urgency. |
| **02** | Sec 7.3 | Pressure Normalization via Historical Percentiles | `src/pressure_engine.py` (`normalize_pressure_expanding`) | **Fully Implemented** | Independent ECDF percentile ranking across expanding chronological windows. |
| **02** | Sec 8.1 & 8.2 | Hierarchical Lookup Engine (Levels 0, 1, 2, 3) | `src/pressure_engine.py` (`build_hierarchical_lookups`) | **Partially Implemented (Defects DEF-01, DEF-02)** | Target metric `expected_runs` was modeled on total team runs, penalizing batters and rewarding wide balls. |
| **02** | Sec 8.3 | Fixed Empirical Bayes Smoothing ($k = 30$ deliveries) | `src/pressure_engine.py` (`build_hierarchical_lookups`) | **Fully Implemented** | Hierarchical shrinkage formula $\hat{\mu} = (n \cdot \mu + 30 \cdot \mu_{\text{parent}}) / (n + 30)$ strictly applied. |
| **03** | Sec 9.1 | Batting Pressure Impact (60% Weight) | `src/crpi_scoring.py` (`calculate_batting_crpi`) | **Partially Implemented (Defect DEF-01)** | Subtracted team expected runs from bat runs, deflating batter added value. |
| **03** | Sec 9.2 | Bowling Pressure Impact (60% Weight) | `src/crpi_scoring.py` (`calculate_bowling_crpi`) | **Partially Implemented (Defect DEF-02)** | Bowlers rewarded with positive prevented runs on wide balls (+0.275 runs/wide). |
| **03** | Sec 11 | Role-Relative Resilience (20% Weight) | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **Partially Implemented (Defect DEF-13)** | Low pressure defined as $Q < 30$, zeroing out delta for death hitters (Russell, Klaasen). |
| **03** | Sec 10 | Match-Level Repeatability via Inverted MAD (20% Weight) | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **Fully Implemented** | Match impact rates computed; MAD calculated and directionally inverted ($Z_{\text{MAD\_inv}}$). |
| **03** | Sec 9.3 & 10 | Standardization Population & MAD Fallback | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **Partially Implemented (Defect DEF-06)** | Standardized across pooled population with `hp_balls >= 50`; global median MAD fallback. |
| **03** | Sec 10 | Empirical Bayes Shrinkage: $W = n / (n + k_p)$ | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **Partially Implemented (Defect DEF-05)** | Regressed toward scalar $0.0$ instead of role-population mean, pulling negative performers up. |
| **03** | Sec 9.3 | Cross-Competition Tier Multipliers | `src/crpi_scoring.py` (`calculate_batting_crpi`, `calculate_bowling_crpi`) | **Partially Implemented (Defect DEF-03)** | Batting tier multiplier numerator included wides while denominator excluded them ($\text{mult} > 1.0$). |
| **03** | Sec 12 | Supplementary All-Rounder Intelligence (ARI) | `src/crpi_scoring.py` (`compute_allrounder_intelligence`) | **Partially Implemented (Defect DEF-07)** | Hardcoded 40-ball gate without opportunity-capped weighting. |
| **03** | Sec 13 | Emerging Competition Crossover Analysis | `src/crpi_scoring.py` (`analyze_emerging_crossover`) | **Partially Implemented (Defect DEF-07)** | Tabulated delivery counts between 2024 and 2025 without computing pressure performance metrics. |
| **04** | Sec 14 | Temporal Backtesting (2022–2024 vs 2025–2026) | `src/validation.py` (`run_temporal_backtest`) | **Partially Implemented (Defect DEF-09)** | Executed correctly in code, but reported in prose as "outstanding" despite $\rho = 0.089$ ($p=0.179$). |
| **04** | Sec 14 | Parameter Sensitivity Grid (11 Variations) | `src/validation.py` (`run_sensitivity_grid`) | **Partially Implemented (Defect DEF-10)** | Generated correctly, but report prose claimed all correlations $> 0.91$ when actual was $0.801$. |
| **04** | Sec 14 | Match-Level Block Bootstrap Stability (100 runs) | `src/validation.py` (`run_match_level_bootstrap`) | **Partially Implemented (Defect DEF-08)** | Code executed, but report prose claimed 90.3% retention when actual output was 46.4%. |
| **04** | Sec 15 | Individual Player Dossiers & Red-Team Assessment | `src/reporting.py` (`generate_player_dossiers`) | **Fully Implemented** | 20 JSON and markdown profiles generated with pace/spin and phase splits. |
| **04** | Sec 16 | Publication Charts & Visual Assets | `src/reporting.py` (`generate_visual_charts`) | **Fully Implemented** | Three high-resolution charts generated in `outputs/charts/`. |
| **04** | Sec 16 | Comprehensive Master Report | `src/reporting.py` (`write_master_methodology_report`) | **Partially Implemented (Defects DEF-08, 09, 10)** | 34 KB detailed report authored, but contained statistical narrative misalignments. |

---

## 3. Critical Path Data Flow Trace

```text
ball_by_ball.csv + matches.csv
       │
       ▼ [01_etl_state.py]
master_state.parquet (195,902 rows, 832 matches, 51 excluded)
       │
       ▼ [02_baselines_pressure.py]
pressure_baseline.parquet (60,965 HP deliveries, 31.12% cutoff)
       │
       ▼ [03_crpi_calculator.py]
batter_rankings.csv (796 batters) & bowler_rankings.csv (556 bowlers)
allrounder_intelligence.csv (148 players) & emerging_crossover_analysis.csv (31 players)
       │
       ▼ [04_validation_output.py]
bootstrap_batters.csv, bootstrap_bowlers.csv, sensitivity_grid.csv, temporal_backtest.json
player_profiles/ (20 files), charts/ (3 PNGs), CRPI_v3_8_Final_Report.md
```

All 4 execution stages run sequentially without manual notebook handoffs. However, the downstream data artifacts inherit the quantitative distortions introduced in Stages 02 and 03.
