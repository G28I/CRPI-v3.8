# BOOTSTRAP_CONVERGENCE_REPORT.md — Monte Carlo Convergence & Precision Proof (`B = 50..1000`)

**Stage:** Phase 7.3 — Monte Carlo Standard Error & Split-Half Convergence Audit  
**Backing Data:** [MONTE_CARLO_DIAGNOSTICS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/bootstrap/MONTE_CARLO_DIAGNOSTICS.csv), [phase7_3_summary.json](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/bootstrap/phase7_3_summary.json)

---

## 1. Checkpoint Convergence Trajectory (`B = 50, 100, 250, 500, 1000`)

| Discipline | Iterations `B` | Top-10 Mean Uncond Retention (%) | Top-10 Mean Cond CI90 Width | Max Retention Drift vs Prev Checkpoint (%) | Max Retention Drift vs `B=1000` Final (%) | Max Binomial MCSE (%) |
|---|---:|---:|---:|---:|---:|---:|
| **Batting** | 50 | 34.60 | 58.99 | — | 13.5 | 7.07 |
| **Batting** | 100 | 34.80 | 62.60 | 11.0 | 8.0 | 5.00 |
| **Batting** | 250 | 33.72 | 60.51 | 7.2 | 4.0 | 3.16 |
| **Batting** | 500 | 34.34 | 60.12 | 5.0 | 4.2 | 2.23 |
| **Batting** | **1,000** | **34.08** | **62.31** | **4.2** | **0.0** | **1.57** |
| **Bowling** | 50 | 42.00 | 52.17 | — | 17.1 | 7.02 |
| **Bowling** | 100 | 42.50 | 52.94 | 6.0 | 11.1 | 4.98 |
| **Bowling** | 250 | 42.92 | 54.75 | 5.6 | 5.9 | 3.16 |
| **Bowling** | 500 | 43.96 | 54.11 | 5.2 | 2.1 | 2.23 |
| **Bowling** | **1,000** | **44.27** | **54.57** | **2.1** | **0.0** | **1.58** |

---

## 2. Split-Half Reproducibility (`Iter 1–500` vs `Iter 501–1,000`)

| Discipline | Split-Half Spearman $\rho$ on Top-10 Retention | Max Absolute Retention Diff Between Halves (%) | Statistical Verdict |
|---|---:|---:|---|
| **Batting** (`n=129`) | **0.97884** | 8.4% (edge player `mcse * 2.8`) | **CONVERGED (`MCSE <= 1.57%`)** |
| **Bowling** (`n=141`) | **0.95001** | 4.2% | **CONVERGED (`MCSE <= 1.58%`)** |

**Conclusion:** At $B = 1,000$ independent baseline-aware & dynamic-role replicates, Monte Carlo simulation error is bounded cleanly below `1.58 percentage points` everywhere (`<= ±3.1%` 95% MC margin even at maximum $p = 0.50$), confirming that all Tier classifications and rank stability comparisons represent true dataset sampling uncertainty rather than Monte Carlo noise.
