# STATISTICAL_CLAIM_RECONCILIATION.md — Phase 7.10.7 Predictive Superiority & Terminology Audit

**Finding Addressed:** `P7-R07` (Unsupported Predictive Superiority, $\rho^2$ Non-Redundancy Overclaims & Adversity Terminology)  
**Backing Data:** [CORRECTED_FORECASTING_RESULTS.csv](CORRECTED_FORECASTING_RESULTS.csv), [PAIRED_BASELINE_COMPARISON_RESULTS.csv](PAIRED_BASELINE_COMPARISON_RESULTS.csv), [../../predictive_research/BASELINE_MODEL_COMPARISON.csv](../../predictive_research/BASELINE_MODEL_COMPARISON.csv), [../../predictive_research/EXPERIMENTAL_MODEL_RESULTS.csv](../../predictive_research/EXPERIMENTAL_MODEL_RESULTS.csv)

---

## 1. Re-Evaluated Leakage-Free Walk-Forward Forecasting Results (`P7-R04` + `P7-R05` Corrected)

After removing inner-split role lookahead (`P7-R04`) and future-conditioned EB population filtering (`P7-R05`), `1,000`-resample paired player-level comparisons against **`Baseline: Conventional Career SR/Econ`** (evaluated strictly on identical eligible test cohorts) show:

### Target B — Future All-Delivery Context Impact (`target_all_impact`, `>= 60` future balls)

| Fold & Discipline (`N_eval`) | Conventional Career SR/Econ $\rho$ `[95% CI]` | Empirical Bayes (`k=300`) $\rho$ `[95% CI]` | EB vs Conv $\Delta\rho$ `[95% CI]` | Ridge (`alpha=50`) $\rho$ | Ridge vs Conv $\Delta\rho$ `[95% CI]` | Hist Model C vs Conv $\Delta\rho$ `[95% CI]` | Statistically Superior at 95%? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| **`2025` Batting (`137`)** | `+0.1874` `[0.016, 0.366]` | `+0.2042` `[0.038, 0.378]` | `+0.0168` `[-0.1050, +0.1312]` | `+0.1577` | `-0.0298` `[-0.1246, +0.0666]` | `-0.0753` `[-0.2794, +0.0929]` | **No (0/9 models)** |
| **`2025` Bowling (`138`)** | `+0.2839` `[0.122, 0.439]` | `+0.2188` `[0.047, 0.376]` | `-0.0651` `[-0.1650, +0.0319]` | `+0.2971` | `+0.0132` `[-0.0765, +0.0917]` | `-0.2466` `[-0.5217, +0.0573]` | **No (0/9 models)** |
| **`2026` Batting (`118`)** | `+0.2013` `[0.021, 0.381]` | `+0.1970` `[0.016, 0.370]` | `-0.0043` `[-0.1177, +0.1104]` | `+0.1918` | `-0.0095` `[-0.0957, +0.0813]` | `-0.2950` `[-0.4810, -0.0880]` | **No (0/9 models)** |
| **`2026` Bowling (`120`)** | `+0.1663` `[-0.004, 0.331]` | `+0.1964` `[0.022, 0.359]` | `+0.0300` `[-0.0748, +0.1325]` | `+0.1664` | `+0.0001` `[-0.0939, +0.0927]` | `-0.3850` `[-0.6755, -0.1048]` | **No (0/9 models)** |

### Target A — Future High-Pressure-Only Context Impact (`target_hp_impact`, `>= 20` future HP balls)

- Across **36 `target_all_impact` comparisons**, **`0 / 36`** models achieved statistically distinct 95% improvement in MAE or Spearman $\rho$ over Conventional Career SR/Econ.
- Across all **72 total paired comparisons** (`target_hp_impact` + `target_all_impact`), only **2 exploratory cells in a single fold (`Train <= 2025 -> Test 2026 Batting target_hp_impact`)** had 95% paired difference intervals excluding zero (`Ridge`: $\Delta\rho = +0.1426$ `[+0.0096, +0.2789]`, $\Delta\text{MAE} = -1.339$ `[-2.529, -0.114]`; `Lasso`: $\Delta\rho = +0.1618$ `[+0.0154, +0.3136]`, $\Delta\text{MAE} = -1.502$ `[-2.924, -0.031]`), in a year where Conventional Career SR had a negative sample correlation (`rho = -0.0926`). In the sibling `2025` Batting `target_hp_impact` fold (`n=104`), both lagged (`Ridge` $\Delta\rho = -0.0439$ `[-0.3052, +0.2282]`, `Lasso` $\Delta\rho = -0.0693$ `[-0.3393, +0.2178]`). Across `72` exploratory tests without multiplicity correction, `2/72` positive cells (`2.8%`) is indistinguishable from multiple-testing noise.
- Furthermore, **Historical Model C CRPI** underperformed Conventional Career SR/Econ in all 8 cells (`delta_spearman_rho` from `-0.0179` to `-0.3850`), significantly worse in 2026 all-delivery Batting (`-0.2950 [-0.4810, -0.0880]`) and Bowling (`-0.3850 [-0.6755, -0.1048]`).

### Inference Limitations Accounting
1. Only **2 partially overlapping future evaluation seasons (`2025`, `2026`)** exist with `93–138` players per fold.
2. Players appear repeatedly across folds and share match-level opponent/pitch variance not fully orthogonalized by single-season player resampling.
3. All candidate ML hyperparameters (`alpha=50`, `alpha=0.5`, `max_depth=2`) and EB `k=300` remain **exploratory** benchmarks rather than validated production forecasters.

**Scientific Conclusion (Negative Forecasting Result):** **NO experimental CRPI variant or shrinkage/ML model demonstrates statistically reliable out-of-time forecasting superiority over conventional career strike rate or economy rate.** Future predictive forecasting (Track B) must be classified strictly as **exploratory / non-superior to conventional baselines**.

---

## 2. Retrospective Value & $\rho^2$ Interpretation Correction

Pre-Phase-7.10 documents (`PREDICTIVE_VALIDITY_REPORT.md` v1) reported:
- Model C vs Conventional Batting SR ($\rho = 0.3984 \implies \rho^2 = 15.9\%$), paraphrased as `"~84% non-redundant context, wicket-cost, resilience & repeatability signal"`.
- Model C vs `-1 * Bowling Strike Rate` ($\rho = 0.3156 \implies \rho^2 = 10.0\%$), paraphrased as `"~90% orthogonal to unconditioned wickets-per-ball"`.

**Corrected Statistical Interpretation:**
- $\rho^2$ between two player rankings measures linear squared rank correlation on a shared cohort; **$1 - \rho^2$ measures rank disagreement / divergence, NOT valid or useful cricket signal.** Pure random noise also achieves $\rho \approx 0 \implies 1 - \rho^2 \approx 100\%$.
- Therefore, rank divergence alone ($\rho = 0.32\text{–}0.48$ vs conventional averages) establishes **only** that Model C incorporates distinct conditioning variables (phase, competition tier, innings, wicket resource cost, MAD penalty, and resilience); evaluating whether those rank differences reflect durable predictive talent requires prospective tests, which showed Model C itself carries null-to-negative next-season correlation (`rho = -0.22 to +0.11`).
- CRPI Model C retains value strictly as a **descriptive retrospective cricket intelligence rubric (Track A)** auditing how players executed in historically identified high-adversity contexts (`Q >= 70`), provided practitioners inspect component sub-metrics (`impact`, `resilience`, `mad`, `hp_balls`) directly alongside conventional benchmarks and tactical scouting video.

---

## 3. Terminology Discipline (Execution Adversity vs Outcome Leverage)

Across updated Phase 7.10 deliverables, documentation, and dashboard copy:
- **`raw_pressure` / `Q >= 70`:** Strictly described as **execution adversity intensity** (deficit vs tiered par, wickets fallen, death-over congestion, required run rate), **never** as win-probability leverage (`|ΔWP|`) or match-outcome criticality (which correlates negatively with `Q` in OOT checks: $\rho = -0.3785$ Inn 1, $\rho = -0.2664$ Inn 2).
- **Shrinkage `kp = 5.0`:** Described strictly as **fixed-strength empirical-Bayes-style role shrinkage** (smoothing parameter chosen a priori rather than data-estimated hierarchical variance ratios).
- **Dashboard & Governance Alignment:** All updated files under `crpi_v38/outputs/phase_7/predictive_research/`, charts, and `crpi_v38/outputs/phase_7/professional_release/dashboard/` adopt these restrained, evidence-exact claims.
