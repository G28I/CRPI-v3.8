# PRESSURE_CONSTRUCT_VALIDITY_REPORT.md — Cricket State Difficulty vs Win-Probability Leverage

**Stage:** Phase 7.4 — Construct Validity & Win-Probability Leverage Investigation  
**Backing Data:** [pressure_construct_validity.json](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/sensitivity/pressure_construct_validity.json)

---

## 1. Empirical Contrast Across CRPI Pressure Strata (195,210 Primary Deliveries)

| Pressure Regime | Deliveries | Share (%) | Mean Wickets Lost | Death Overs Share (%) | Mean Innings 2 RRR | Mean Innings 1 Par Deficit | Mean Team Runs / Ball | Empirical Wicket Rate (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Low Pressure (`Q < 30`)** | 47,453 | 24.31% | 0.58 | 5.15% | 6.64 RPO | -10.68 runs | 1.3926 | **4.32%** |
| **Moderate Pressure (`30 <= Q < 70`)** | 87,538 | 44.84% | 2.12 | 15.79% | 9.61 RPO | -19.62 runs | 1.4537 | **4.90%** |
| **High Pressure (`Q >= 70`)** | **60,219** | **30.85%** | **5.17** | **45.96%** | **18.75 RPO** | **+11.96 runs** | **1.3669** | **6.86%** |

CRPI's threshold (`Q >= 70.0`) cleanly isolates states of intense **cricket execution adversity**: batters arrive with `5.17` average wickets down (`+4.59` more wickets down than low pressure), predominantly during death overs (`45.96%`), facing an average Innings 2 required rate of `18.75 RPO` (`+12.11 RPO` above low pressure) or an Innings 1 scoring deficit of `+11.96` runs behind par, where team scoring drops (`1.3669` vs `1.4537` in moderate states) and dismissal hazard spikes by **+59% relative (+2.54 pp absolute, `6.86%` vs `4.32%`)**.

---

## 2. Out-of-Time Win-Probability Leverage Test (Critical Conceptual Distinction)

An L2-regularized logistic win-probability model was fit strictly on `<= 2024` states and evaluated strictly out-of-time on `2025–2026` (`40,771` Innings 1 deliveries; `36,882` Innings 2 deliveries):

| Innings | OOT Deliveries (`2025–2026`) | OOT WP Brier Score | OOT WP Log-Loss | Spearman $\rho(Q, |\Delta\text{WP}|)$ | Spearman $\rho(Q, \text{WP Closeness})$ |
|---|---:|---:|---:|---:|---:|
| **Innings 1** | 40,771 | 0.2271 | 0.6457 | **-0.3785** | **-0.2411** |
| **Innings 2** | 36,882 | 0.1367 | 0.4188 | **-0.2664** | **-0.1558** |

### Why High `Q` Correlates Negatively With Single-Ball Win-Probability Leverage

This finding is **not** a bug — it is a genuine mathematical property of how T20 scoring-deficit indices differ from match-closeness leverage indices:

1. **Adversity Intensity vs Outcome Leverage:** CRPI's `raw_pressure` measures **how deep in trouble/difficulty the batting side is** (`par_deficit`, `RRR / err_benchmark`, `pre_wickets`). Once a chasing team reaches `5.17` wickets lost requiring `18.75 RPO`, win probability has already decayed toward the flat lower tail of the logistic curve ($p \approx 0.05\text{–}0.15$), where $p(1-p)$ is small and a single boundary (`+4` runs) or dismissal moves team win probability less than during a balanced knife-edge contest (`30 <= Q < 70`, mean `RRR = 9.61`, $p \approx 0.50$, where `closeness = 1 - 2|p - 0.5|` peaks).
2. **Consequence for Franchise Interpretation:**
   - **What CRPI Measures Well:** Individual skill execution and survival under **high adversity / steep deficit / late-innings wicket collapse (`Q >= 70`)**. This naturally includes rescue acts and lower-order acceleration even when match win probability is already tilted against the batting team ("near-lost-cause" chasers vs genuine turnaround chases).
   - **What CRPI Does Not Separate by Default:** High-leverage knife-edge states ($p \in [0.30, 0.70]$) vs low-win-probability rescue states ($p < 0.15$). Future franchise tactical views should display a **Win-Probability Context tag** or complementary leverage-weighted filter alongside CRPI so scouts can distinguish "clutch in 50/50 finishes" from "garbage-time / steep-deficit boundary hitting."
