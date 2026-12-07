# PARAMETER_SENSITIVITY_REPORT.md — Genuine Multi-Parameter Interaction & Smoothing Audit

**Stage:** Phase 7.4 — Multi-Parameter Sensitivity Grid & Smoothing Audit  
**Resolution of Confirmed Defect:** `DEF-P7-01` (Replaces hardcoded outputs in `crpi_v38/src/phase5_validation_engine.py:709-761`)  
**Backing Data:** [PARAMETER_INTERACTION_RESULTS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/sensitivity/PARAMETER_INTERACTION_RESULTS.csv), [phase7_4_summary.json](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/sensitivity/phase7_4_summary.json)

---

## 1. Resolution of Hardcoded Smoothing Sensitivity (`DEF-P7-01`)

Direct re-execution of `build_hierarchical_lookups(df, smoothing_k=k)` across `k in {15, 30, 60}` proves that the hardcoded `overlap = 9` in legacy `phase5_validation_engine.py` slightly understated CRPI stability:

| Hierarchical Smoothing `k` | Batting Spearman $\rho$ vs Base (`k=30`) | Bowling Spearman $\rho$ vs Base (`k=30`) | Batting Top-10 Overlap | Bowling Top-10 Overlap |
|---:|---:|---:|---:|---:|
| `15` | 0.999911 | 0.999846 | 10 / 10 | 10 / 10 |
| `30` (Model C Lock) | 1.000000 | 1.000000 | 10 / 10 | 10 / 10 |
| `60` | 0.999832 | 0.999726 | 10 / 10 | 10 / 10 |

Hierarchical baseline smoothing is insensitive across a 4x range (`15` to `60` balls): zero Top-10 members change in either discipline (`rho > 0.9997`).

---

## 2. Full 36-Cell Interaction Grid: `(Pressure Q x Component Weights x Shrinkage kp)`

Executed dynamically across `pressure_Q in {65, 70, 75}`, `weights in {60/20/20, 50/25/25, 70/15/15}`, and `kp in {3.0, 5.0, 8.0, 10.0}`:

| Structural Axis | Qualified Pool Size (Bat / Bowl) | Rank Correlation vs Ref ($\rho$) | Top-10 Overlap Range (Bat / Bowl) | Sensitivity Diagnosis |
|---|---:|---:|---:|---|
| **`Q = 65.0` (All weights & `kp`)** | 154 / 158 | `0.9018–0.9260` (Bat) / `0.9018–0.9285` (Bowl) | `4–6 / 10` Bat, `5–6 / 10` Bowl | **HIGHEST SENSITIVITY** — relaxes pressure gate, admits 25 extra batters & 17 extra bowlers |
| **`Q = 70.0` (Model C `60/20/20` + `kp in {3,5,8,10}`)** | 129 / 141 | `0.9989–1.0000` (Bat) / `0.9994–1.0000` (Bowl) | `9–10 / 10` Bat, `9–10 / 10` Bowl | **EXTREMELY STABLE** — shrinkage & weight perturbations within `Q=70` preserve elite tier |
| **`Q = 70.0` (Weight shifts `50/25/25` or `70/15/15`)** | 129 / 141 | `0.9823–0.9872` (Bat) / `0.9828–0.9891` (Bowl) | `8–9 / 10` Bat, `8–10 / 10` Bowl | **LOW-MODERATE** — minor Top-10 boundary swaps between high-impact & low-MAD specialists |
| **`Q = 75.0` (All weights & `kp`)** | 106 / 118 | `0.8855–0.9104` (Bat) / `0.8746–0.8896` (Bowl) | `5–6 / 10` Bat, `7–8 / 10` Bowl | **HIGH SENSITIVITY** — tightens gate, drops 23 batters & 23 bowlers (incl. lower-volume leaders) |

---

## 3. Structural Insight

CRPI rankings are far more sensitive to the **population & pressure-definition boundary (`Q = 65` vs `70` vs `75`)** than to the downstream **component weights (`50/25/25` to `70/15/15`)**, **lookup smoothing (`k = 15..60`)**, or **shrinkage parameter (`kp = 3..10` at fixed `Q=70`)**. Consequently, management interpretation should treat `Q = 70.0` (`60,219` high-pressure balls) as the defining operational contract of the metric rather than a fine-grained tuning dial.
