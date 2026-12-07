# CROSS_COMPETITION_CALIBRATION_REPORT.md — Competition Calibration, Residual Bias & Cross-Tier Transfer

**Stage:** Phase 7.5 — Competition Strength Calibration & Hierarchical Residual Bias  
**Script:** `crpi_v38/research/phase_7/competition_calibration/run_phase7_5_calibration.py`  
**Backing Data:** [COMPETITION_RESIDUAL_DIAGNOSTICS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/competition_calibration/COMPETITION_RESIDUAL_DIAGNOSTICS.csv), [PLAYER_CROSSOVER_ANALYSIS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/competition_calibration/PLAYER_CROSSOVER_ANALYSIS.csv), [LEAVE_ONE_COMPETITION_OUT_RESULTS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/competition_calibration/LEAVE_ONE_COMPETITION_OUT_RESULTS.csv)

---

## 1. Systematic Competition-Tier Scoring & Residual Bias Audit

Model C intentionally locks a **uniform `1.00` competition tier multiplier** across all 826 primary matches (`IPL = 360`, `T20I = 436`, `Emerging = 30`). Evaluating empirical scoring rates and hierarchical lookup residuals across the locked Policy A dataset (`195,210` regular deliveries; `60,219` high-pressure deliveries) reveals persistent environment stratification:

| Competition Tier / Phase | Matches | Deliveries | HP Deliveries (%) | Mean Team Runs / Ball | Mean Team Residual (All) | Mean Batter Residual (All) | Mean Batter Residual (HP) | Mean Bowler Run Residual (HP) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **IPL (Overall)** | 360 | 86,245 | 25,548 (29.62%) | **1.4819** | **+0.0800** | **+0.0868** | **+0.0608** | **+0.0608** |
| **T20I (Overall)** | 436 | 101,992 | 32,522 (31.89%) | **1.3627** | **+0.0302** | **+0.0309** | **+0.0147** | **+0.0153** |
| **Emerging (Overall)** | 30 | 6,973 | 2,149 (30.82%) | **1.2718** | **-0.0361** | **-0.0329** | **-0.1037** | **-0.1043** |
| IPL Powerplay | 360 | 26,816 | 1,764 (6.58%) | 1.4611 | +0.1324 | +0.1416 | +0.0852 | +0.0807 |
| IPL Middle | 359 | 39,574 | 11,849 (29.94%) | 1.3996 | +0.0698 | +0.0768 | +0.0950 | +0.0964 |
| IPL Death | 357 | 19,855 | 11,935 (60.11%) | 1.6741 | +0.0293 | +0.0314 | +0.0221 | +0.0212 |
| T20I Powerplay | 436 | 32,323 | 1,999 (6.18%) | 1.3253 | +0.0622 | +0.0649 | -0.0019 | -0.0025 |
| T20I Death | 428 | 22,563 | 14,717 (65.23%) | 1.5481 | -0.0144 | -0.0138 | +0.0107 | +0.0122 |
| Emerging Middle | 30 | 3,210 | 986 (30.72%) | 1.1333 | -0.0634 | -0.0651 | -0.1201 | -0.1187 |

### Key Mechanism Explaining Systematic Bias
Lookups shrink `(tier, innings, phase, resource_state)` cells toward global phase means with `k = 30`, **AND** are lagged strictly to `<= year - 1` (while Scoring Power in IPL accelerated sharply in 2024–2026!). Because IPL scoring is `1.4819` runs/ball (+0.1192 above T20I, +0.2101 above Emerging), lagged + smoothed expectations lag behind rising IPL scoring environments (**+6.08 runs/100b mean positive batting residual in IPL HP**, vs **+1.47 in T20I HP** and **-10.37 in Emerging HP**!). Bowlers face the exact mirror sign (`+6.08` more runs conceded vs expected in IPL HP = systemic batting-scoring inflation handicap on IPL bowlers!).

---

## 2. Paired Within-Player Crossover Analysis (IPL vs T20I)

Across players logging `>= 40` high-pressure balls in **both** IPL and T20I (`crossover_summary.json`):

| Discipline | Paired Crossover Players | Mean IPL HP Impact | Mean T20I HP Impact | Paired Mean Diff (IPL - T20I) | Paired t-test p-value | Spearman $\rho$ (IPL vs T20I) | Spearman p-value |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Batting** | 54 | -1.08 | +6.29 | -7.38 runs/100b | 0.3835 | **0.1575** | 0.2552 |
| **Bowling** | 69 | -14.94 | -5.81 | -9.12 runs/100b | 0.0914 | **0.1285** | 0.2925 |

- Even within the **exact same players**, cross-competition high-pressure rank correlation between IPL and T20I is weak and statistically indistinguishable from zero ($\rho = 0.1575, p = 0.255$ batting; $\rho = 0.1285, p = 0.293$ bowling).
- Representative high-variance within-player divergences from `PLAYER_CROSSOVER_ANALYSIS.csv` include Nicholas Pooran (`+45.40` IPL vs `-9.06` T20I), Jos Buttler (`+43.96` IPL vs `-24.67` T20I), Sanju Samson (`+22.20` IPL vs `-50.04` T20I), contrasted with Andre Russell (`+33.76` IPL vs `+66.98` T20I) and Suryakumar Yadav (`+32.74` IPL vs `+52.56` T20I).

---

## 3. Leave-One-Competition-Out (LOCO) Sensitivity Analysis

| LOCO Subset Scenario | Matches | Qual Gate | Qualified Batters / Common | Bat $\rho$ vs Full | Bat Top-10 Overlap | Qualified Bowlers / Common | Bowl $\rho$ vs Full | Bowl Top-10 Overlap |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Full Policy A (All 3 Tiers) | 826 | 120b/10m | 129 / 129 | 1.0000 | 10 / 10 | 141 / 141 | 1.0000 | 10 / 10 |
| Exclude Emerging (IPL + T20I Only) | 796 | 120b/10m | 128 / 128 | 0.9898 | **8 / 10** | 139 / 139 | 0.9947 | 10 / 10 |
| Exclude T20I Asia Cups (IPL + Bilat + Emg) | 788 | 120b/10m | 121 / 121 | 0.9789 | **9 / 10** | 138 / 138 | 0.9892 | 10 / 10 |
| **IPL Only (Strict Domestic Pinnacle)** | 360 | 80b/7m | 88 / 72 | **0.8130** | **5 / 10** | 91 / 82 | **0.8239** | **3 / 10** |
| **T20I Only (Asia Cups + Bilaterals)** | 436 | 80b/7m | 109 / 85 | **0.8622** | **6 / 10** | 119 / 95 | **0.7653** | **5 / 10** |

Removing `30` Emerging matches preserves `rho = 0.99` globally yet swaps **`2/10` Top-10 batters**, whereas isolating strictly **IPL-only (`360` matches)** retains just **`5/10` batters** ($\rho = 0.813$) and **`3/10` bowlers** ($\rho = 0.824$) from the pooled leaderboard.
