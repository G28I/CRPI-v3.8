# CRPI v3.8 — Formal Disclosure: Predictive Validity, Out-of-Time Validation & Statistical Generalizability
**Document Reference:** `crpi_v38/outputs/final_submission/phase_6_2_1/predictive_validity_disclosure.md`  
**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Governance Scope:** Independent Statistical Disclosure & Epistemological Boundaries  
**Status:** Mandatory Governance Disclosure

---

## 1. Executive Summary & Epistemological Boundaries

To ensure complete scientific integrity, this disclosure formally establishes the statistical boundaries of the CRPI v3.8 model. 

In predictive modeling and cricket analytics, practitioners must strictly separate three distinct concepts that are frequently conflated:

```
+---------------------------------------------------------------------------------------------------+
|                        THREE DISTINCT LEVELS OF STATISTICAL VALIDITY                              |
+---------------------------------------------------------------------------------------------------+
| 1. Retrospective Descriptive Validity:                                                           |
|    Measures how accurately the metric scores and ranks observed historical performance in the    |
|    specific high-pressure deliveries included in the 826-match primary dataset (2022–2024).      |
|    -> STATUS: ESTABLISHED & VERIFIED (Rigorous expected-performance baselines, DEF-03/05/06/13).  |
+---------------------------------------------------------------------------------------------------+
| 2. Bootstrap Ranking Stability:                                                                   |
|    Measures whether the historical ranking is robust or fragile against random resampling of the  |
|    observed matches within the primary sample (1,000-replicate block bootstrap).                  |
|    -> STATUS: ESTABLISHED & QUANTIFIED (Mean retention: 37.0% Batters, 49.6% Bowlers).            |
+---------------------------------------------------------------------------------------------------+
| 3. Future Predictive Validity (Out-of-Time Generalizability):                                     |
|    Measures whether high historical CRPI scores successfully predict high performance in unseen   |
|    future seasons under high pressure.                                                            |
|    -> STATUS: WEAK / NOT ESTABLISHED (Empirical OOT rank correlations near zero or negative).     |
+---------------------------------------------------------------------------------------------------+
```

**CRITICAL METHODOLOGICAL MANDATE:**  
High bootstrap retention and narrow confidence intervals **DO NOT PROVE PREDICTIVE POWER**. Bootstrap stability evaluates internal sampling variability of historical data; it does not measure external temporal stationarity across future tournament seasons.

---

## 2. Empirical Out-of-Time Backtesting Results

In Phase 5.1, the validation engine evaluated the primary Model C scoring architecture against held-out future seasons (2025 and 2026 out-of-time datasets). The empirical Spearman rank correlations between trained historical CRPI scores and subsequent out-of-time performance were as follows:

### Table 2.1: Out-of-Time Rank Correlations ($r_s$)

| Evaluation Horizon | Batting Rank Correlation ($r_s$) | Bowling Rank Correlation ($r_s$) | Top-10 Candidate Overlap | Statistical Interpretation |
|:---:|:---:|:---:|:---:|---|
| **2025 Out-of-Time Season** | **+0.1457** | **+0.0253** | 1 / 10 Batters, 2 / 10 Bowlers | **Weak positive correlation**; rank ordering is nearly orthogonal to future season. |
| **2026 Out-of-Time Season** | **-0.1639** | **+0.0087** | 0 / 10 Batters, 1 / 10 Bowlers | **Zero to slightly negative correlation**; historical clutch score fails to forecast future rank. |

### 2.2 Top-10 Survival Analysis
In the 2025 out-of-time evaluation:
- Only **1 out of the 10** top-ranked historical batters remained in the Top 10 during the 2025 pressure sample.
- Only **2 out of the 10** top-ranked historical bowlers remained in the Top 10 during the 2025 pressure sample.
In the 2026 out-of-time evaluation:
- **0 out of the 10** historical top batters repeated as Top 10 performers.
- **1 out of the 10** historical top bowlers repeated as Top 10 performers.

These empirical results demonstrate unequivocally that single-season pressure performance in T20 cricket exhibits extreme year-over-year regression to the mean and sample stochasticity.

---

## 3. Structural Causes of Low Predictive Generalizability

The low temporal correlation observed across unseen seasons is not an architectural flaw unique to CRPI v3.8. Rather, it is a structural reality of high-pressure cricket analytics driven by four foundational factors:

1. **Extreme Sample Sparsity in Future Seasons**: Even an active international finisher or death bowler typically faces only 30–60 balls under extreme pressure ($Q \ge 70$) in any single calendar year. At 30 deliveries, random variance (e.g., a dropped catch, an edge running for four, a single misfield) dominates skill.
2. **Tactical Adaptation & Counter-Strategy**: Once a bowler or batter achieves elite historical ratings under pressure, opposition video analysts design specific plans (e.g., targeted field placements, wide yorker execution, bouncer traps) that alter subsequent delivery distributions.
3. **Role Shift and Lineup Churn**: Players frequently change batting order positions (e.g., shifting from #3 to #6) or bowling phases across franchises and seasons, altering their expected-performance baselines.
4. **Non-Stationarity of Match Contexts**: Pitch conditions, boundary dimensions, and team target profiles vary drastically between venues (e.g., Wankhede vs. Chepauk vs. Kensington Oval), breaking cross-season stationarity.

---

## 4. Operational Recommendations for Decision-Makers

Professional cricket analysts and decision-makers must interpret the CRPI v3.8 deliverables with appropriate scientific restraint:

1. **Do Not Treat Historical Rankings as Deterministic Forecasts**: A high point score ($CRPI > 60$) confirms that a player executed exceptionally well under pressure during the 2022–2024 primary window. It provides no statistical guarantee that they will dominate high-pressure moments in 2025 or 2026.
2. **Rely on Output B (Reliability Shortlist), Not Output A (Point Estimates)**: When evaluating candidates, decision-makers must prioritize players with high match volume ($\ge 30$ matches) and compact rank intervals (e.g., Tilak Varma, Sunil Narine, Akeal Hosein) over explosive small-sample point-estimate leaders (e.g., Matthew Wade, Sai Kishore).
3. **Triangulate with Tactical Scouting**: Quantitative pressure metrics must serve as an evidentiary filter, not an automated selection engine. Qualitative biomechanical analysis, phase versatility, and fitness profiles must complement the retrospective statistical baseline.
