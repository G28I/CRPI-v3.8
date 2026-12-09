# PREDICTIVE_VALIDITY_REPORT.md — Retrospective Construct vs Leakage-Free Prospective Evaluation

**Stage:** Phase 7.6 (Updated per Phase 7.10.4–7.10.7 Corrections)  
**Canonical Scripts:** [chronological_forecasting.py](../../../research/phase_7/forecasting/chronological_forecasting.py), [run_phase7_10_4_5_6_7_forecasting.py](../../../research/phase_7/corrections/run_phase7_10_4_5_6_7_forecasting.py)  
**Backing Data:** [track_a_retrospective.json](track_a_retrospective.json), [reported_oot_reproduction.csv](reported_oot_reproduction.csv), [BASELINE_MODEL_COMPARISON.csv](BASELINE_MODEL_COMPARISON.csv), [EXPERIMENTAL_MODEL_RESULTS.csv](EXPERIMENTAL_MODEL_RESULTS.csv), [PAIRED_BASELINE_COMPARISON_RESULTS.csv](../corrections/phase_7_10/PAIRED_BASELINE_COMPARISON_RESULTS.csv)

---

## 1. Track A — Retrospective Rank Divergence (`n=129` Batters, `n=141` Bowlers)

Comparing locked Model C CRPI against unconditioned season-spanning box-score averages over the locked 826-match Policy A cohort measures **how differently CRPI orders players relative to raw aggregates**:

| Discipline | Qualified `N` | Conventional Benchmark | Spearman $\rho$ | Methodological Basis of Divergence |
|---|---:|---|---:|---|
| Batting | 129 | Model C CRPI vs Conventional Strike Rate | 0.3984 | Context baseline + wicket-cost (`-10`) + resilience + MAD penalty + `kp=5.0` shrinkage |
| Batting | 129 | Model C CRPI vs Conventional Batting Average | 0.4815 | Filters to `Q >= 70` deliveries and weights scoring rate alongside survival |
| Bowling | 141 | Model C CRPI vs `-1 * Conventional Economy` | 0.3931 | Phase/tier/neutral-extras conditioning + `+10` wicket reward + role standardization |
| Bowling | 141 | Model C CRPI vs `-1 * Conventional Strike Rate` | 0.3156 | Incorporates economy control and role-stratified consistency alongside strike rate |

**Interpretive Caution (`P7-R07`):** Rank divergence ($1 - \rho^2$) indicates that CRPI captures distinct conditioning rules relative to box-score averages; it does **not** prove that the divergence represents validated predictive skill or automatic scouting superiority.

---

## 2. Exact Historical Phase 5.1 OOT Metric Reconciliation (`P7-R06`)

Re-running **Model D (`use_tier_multiplier=True`)** on `primary_pressure_baseline.parquet` with historical cutoffs (`<= 2024`: `>= 50` HP balls, `>= 5` HP matches vs single test season `>= 25` HP balls, `>= 3` HP matches) reproduces [PHASE_5_1_FINAL_STATISTICAL_AUDIT.md](../../../../PHASE_5_1_FINAL_STATISTICAL_AUDIT.md) line-by-line to 4 decimal places:

| Test Season | Discipline | `N` | Reproduced Spearman $\rho$ (`Model D`) | `p`-value | Kendall $\tau$ | Top-10 Overlap | Locked `Model C` Ref $\rho$ |
|---|---|---:|---:|---:|---:|---:|---:|
| `2025` | Batting | 82 | `+0.1457` | 0.1915 | `+0.1009` | 0 / 10 | `+0.1467` |
| `2025` | Bowling | 90 | `+0.0253` | 0.8126 | `+0.0182` | 0 / 10 | `+0.0256` |
| `2026` | Batting | 58 | `-0.1639` | 0.2189 | `-0.1059` | 0 / 10 | `-0.1711` |
| `2026` | Bowling | 64 | `+0.0087` | 0.9459 | `-0.0069` | 1 / 10 | `+0.0081` |

---

## 3. Track B — Leakage-Free Walk-Forward Forecasting & Paired Baseline Tests (`P7-R04/05/07`)

After remediating inner-split role leakage (`P7-R04`) and removing future participation filters from EB role priors (`P7-R05`), all candidates were tested across identically eligible future player sets using `1,000` paired bootstrap resamples against **`Conventional Career SR/Econ`**:

### Target A: Future High-Pressure-Only Context Impact (`target_hp_impact`, `>= 20` future HP balls)
- **Fold 1 (`Train <= 2024 -> 2025`, Bat `104`, Bowl `123`):** Historical Model C achieves $\rho = -0.0209$ `[-0.2075, +0.1907]` (Bat) and `+0.0412` `[-0.1574, +0.2480]` (Bowl); Conventional Career SR/Econ scores `+0.1363` / `+0.1216`. **0 / 9** alternatives beat Conventional Career SR/Econ at 95% confidence.
- **Fold 2 (`Train <= 2025 -> 2026`, Bat `93`, Bowl `112`):** Historical Model C scores `-0.1105` (Bat) and `+0.0074` (Bowl). Only 1 fold (`2026 Batting`) showed narrow paired deltas favoring `Ridge`/`Lasso` (`Delta rho = +0.1426/+0.1618`) in a sample where Conventional Career SR scored `-0.0926`; across 72 paired hypothesis checks this does not establish general superiority.

### Target B: Future All-Delivery Context Impact (`target_all_impact`, `>= 60` future legal balls)

| Fold & Discipline (`N_eval`) | Conventional Career SR/Econ $\rho$ `[95% CI]` | Empirical Bayes (`k=300`) $\rho$ `[95% CI]` | Ridge (`alpha=50`) $\rho$ | Hist Model C $\rho$ `[95% CI]` | Paired $\Delta\rho$ (`EB vs Conv`) `[95% CI]` | Superior at 95%? |
|---|---:|---:|---:|---:|---:|:---:|
| **`2025` Batting (`137`)** | `+0.1874` `[0.016, 0.366]` | `+0.2042` `[0.038, 0.378]` | `+0.1577` | `+0.1121` `[-0.058, 0.284]` | `+0.0168` `[-0.1050, +0.1312]` | **No** |
| **`2025` Bowling (`138`)** | `+0.2839` `[0.122, 0.439]` | `+0.2188` `[0.047, 0.376]` | `+0.2971` | `+0.0373` `[-0.142, 0.210]` | `-0.0651` `[-0.1650, +0.0319]` | **No** |
| **`2026` Batting (`118`)** | `+0.2013` `[0.021, 0.381]` | `+0.1970` `[0.016, 0.370]` | `+0.1918` | `-0.0937` `[-0.270, 0.113]` | `-0.0043` `[-0.1177, +0.1104]` | **No** |
| **`2026` Bowling (`120`)** | `+0.1663` `[-0.004, 0.331]` | `+0.1964` `[0.022, 0.359]` | `+0.1664` | `-0.2187` `[-0.386, -0.033]` | `+0.0300` `[-0.0748, +0.1325]` | **No** |

---

## 4. Definitive Scientific Conclusion

1. **CRPI Model C is strictly a Retrospective Descriptive Framework (Track A):** It summarizes historical high-adversity (`Q >= 70`) execution reliably across observed innings, but trails simple career box-score rates when directly forecasting future single-season impact (`Delta rho = -0.295` Batting `2026`, `-0.385` Bowling `2026`).
2. **Negative Forecasting Result (`P7-R07`):** Neither Empirical Bayes all-delivery shrinkage (`k=300`) nor regularized linear/tree models (`Ridge`, `Lasso`, `Shallow GBR`) demonstrate statistically reliable prospective superiority over simple `Conventional Career SR/Econ` (`0 / 36` paired 95% intervals on all-delivery targets). Complex non-linear trees (`GBR`) degrade out-of-time accuracy further (`-0.0646` Bat `2026`).
3. **Practical Guidance:** Prospective evaluation remains **exploratory**. Franchise planning must rely on multi-year career baselines paired with context-stratified retrospective diagnostics (`Phase 7.7`) rather than treating historical CRPI scores as point forecasts of next-season performance.
