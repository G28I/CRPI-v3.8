# BOOTSTRAP_METHODOLOGY_AUDIT.md — Baseline-Aware & Role-Aware 1,000-Replicate Bootstrap Audit

**Stage:** Phase 7.3 — Bootstrap Methodology, Pipeline Re-Fitting Uncertainty & Role-Switching Audit  
**Engines Audited:**
- Historical Submission Bootstrap: `crpi_v38/run_phase6_2_3_bootstrap_1000.py` (Fixed baseline, fixed player role)
- Phase 7.3 Reference & Fast Vectorized Engine: `crpi_v38/research/phase_7/uncertainty/benchmark_phase7_3_bootstrap.py` & `run_phase7_3_bootstrap.py`
**Backing Data:** [CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/bootstrap/CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv), [RANKING_STABILITY_COMPARISON.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/bootstrap/RANKING_STABILITY_COMPARISON.csv), [phase7_3_summary.json](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/bootstrap/phase7_3_summary.json)

---

## 1. Computational Architecture & Exact Parity Verification

Because naive pandas re-execution of Stage 01 + Stage 02 + Stage 03 across one bootstrap replicate averaged `47.51 s/rep` (`benchmark_timing.json` -> `~13.2` hours serial), Phase 7.3 engineered an **exact match-multiplicity vectorized NumPy bootstrap (`run_phase7_3_bootstrap.py`)** preserving duplicate match draws strictly via integer multiplicity vector `mult[m]`:
- Refits `determine_player_roles()`, Innings 1 causal `expected_remaining_runs`, expanding pressure percentile cutoffs (`Q >= 70.0`), 4-level hierarchical lookups (`k = 30`), and both **Fixed-Role Baseline-Aware** and **Dynamic-Role Baseline-Aware** Model C CRPI scores across `1,000` seeded (`RANDOM_SEED = 42`) season × competition-tier stratified match replicates.
- **Zero-Approximation Verification:** Strictly cross-checked against `run_single_baseline_aware_replicate()` on Replicates 0 and 1:
  - **Replicate 0:** `bat_max_score_diff = 2.84e-14`, `0` rank diffs; `bowl_max_score_diff = 1.42e-14`, `0` rank diffs.
  - **Replicate 1:** `bat_max_score_diff = 2.13e-14`, `0` rank diffs; `bowl_max_score_diff = 2.84e-14`, `0` rank diffs.
- Executed full `1,000`-replicate ensemble in **`354.78 s` (`0.3548 s/rep`)** — a **134x wall-clock speedup** with machine-zero numerical drift.

---

## 2. Structural Comparison: Fixed-Baseline P6.2.3 vs Baseline-Aware (FR-BA) vs Dynamic-Role Baseline-Aware (DR-BA)

### 2.1 Top-10 Cohort Averages (`N = 1,000` Replicates)

| Discipline & Cohort | Phase 6.2.3 Mean Uncond Retention (%) | Fixed-Role Baseline-Aware (%) | Dynamic-Role Baseline-Aware (%) | Mean Role Switch Rate (%) | Spearman $\rho$ (P6 Med Rank vs DR Med Rank) |
|---|---:|---:|---:|---:|---:|
| **Batting Top 10** (`n=10`) | 36.64% | 34.29% | **34.08%** | 6.87% | 0.9758 |
| **Batting Ranks 11–25 Bubble** (`n=15`) | 14.39% | 14.30% | **12.98%** | 11.09% | 0.4230 |
| **Batting All Qualified** (`n=129`) | 6.57% | 6.57% | **6.51%** | 11.48% | 0.9782 |
| **Bowling Top 10** (`n=10`) | 48.71% | 46.47% | **44.27%** | 7.97% | 0.9451 |
| **Bowling Ranks 11–25 Bubble** (`n=15`) | 9.29% | 9.86% | **10.52%** | 3.86% | 0.6535 |
| **Bowling All Qualified** (`n=141`) | 5.74% | 5.80% | **5.76%** | 6.56% | 0.9734 |

### 2.2 Important Apples-to-Apples Note on Rank Intervals
In Phase 6.2.3 (`corrected_model_c_bootstrap_batters.csv`), `rank_ci_90_low`/`rank_ci_90_high` injected worst-case penalty ranks (`~127–145`) for non-qualifying iterations, while `conditional_median_rank` excluded failed draws. Phase 7.3 cleanly reports **conditional-on-qualifying 90% intervals (`[p5, p95]`) separately from qualification failure rate (`100 - eval_pct`)**:
- For **`100%`-qualified stars** (zero penalty tail in both versions), accounting for baseline + role uncertainty **widens** rank confidence intervals consistently (`median_width_ratio_dr_vs_p6 = 1.081x` for Batting Top 10; e.g., Tim David `55 -> 60`, Namboori Tilak Varma `35 -> 38`, Tristan Stubbs `51 -> 66.1`, Shashank Singh `53 -> 69`, Sunil Narine `25 -> 31`, Kagiso Rabada `84 -> 100`, Mohit Sharma `90 -> 100.2`).
- For **boundary-gate leaders** (`eval_pct < 95%`), baseline-aware resampling highlights heightened gate vulnerability for **Sai Kishore** (`eval_pct = 75.4%`, unconditional Top-10 retention drops from **`74.4%` -> `62.8%`**; conditional rank CI `[1, 17]`) and stability for **Matthew Wade** (`eval_pct = 93.7%`, unconditional Top-10 retention **`76.9%`** vs `76.1%`; conditional rank CI `[1, 22]`).

---

## 3. Role-Boundary Fragility Finding (Phase 7.3 Discovery)

Re-fitting `determine_player_roles()` inside each match resample exposes boundary-sensitive players invisible to fixed-role bootstraps:
1. **Kagiso Rabada (Point #8 Bowler):** Switches between `Powerplay Specialist` and `Multi-Phase` in **`55.9%` of replicates**. Because comparing his stats against `Multi-Phase` peers lowers his standardized Z-score relative to the sparser `Powerplay Specialist` pool, his unconditional Top-10 retention drops sharply from **`23.2%` (`P6.2.3`) / `20.7%` (`FR-BA`) to `5.5%` (`DR-BA`)** (`ci90_width = 100.0`).
2. **Tristan Stubbs (Point #5 Batter):** Switches roles in **`38.6%` of replicates**, expanding 90% rank interval width `+29.6%` (`51.0 -> 66.1`) and shifting retention `33.3% -> 27.9%`.
3. **Akeal Hosein (Point #12 Batter):** Switches roles in **`51.3%` of replicates** (`Lower/Tail <-> Finisher`), lowering batting retention `23.3% -> 15.6%` (meanwhile his #2 **Bowling** record never switches role, holding steady at **`66.6%` DR-BA**).
4. **Anchored Low-Switch Core Elites:** **Abrar Ahmed (`0.5%` switch, `68.9%` DR-BA)**, **Akeal Hosein Bowling (`0.0%`, `66.6%`)**, **Sunil Narine (`0.0%`, `46.9%`)**, and **Namboori Tilak Varma (`0.3%`, `44.1%`)** remain invariant across role re-estimation.
