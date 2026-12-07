# CRPI v3.8 — Complete Project Journey & Architectural Decision Register
## Comprehensive Chronology of Research, Modeling Innovations & Governance Milestones

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Author:** Ramakrishna Chitiprolu  
**Document Classification:** Official Engineering Journey & Architectural Register  
**Primary Model Configuration:** Model C ($k_p = 5.0$, Hierarchical Situational Par, Uniform $m_{\text{tier}} \equiv 1.00$)  
**Status:** **PERMANENTLY LOCKED & AUDITED**  

---

## 1. Project Mandate & Vision

Traditional cricket analytics evaluates player capabilities using bulk volume metrics—batting strike rate, batting average, bowling economy rate, and bowling strike rate. In Twenty20 cricket, these metrics suffer from severe leverage blindness: scoring 20 runs off 10 balls during a dead-rubber middle overs phase is treated identically to scoring 20 runs off 10 balls needing 22 off the final two overs against world-class death bowling.

The **Cricket Pressure Reliability Intelligence (CRPI v3.8)** framework was commissioned to establish an objective, delivery-by-delivery, context-conditioned index measuring true crisis reliability. Spanning 826 completed 20-over fixtures (195,210 regular legal deliveries, 60,219 high-pressure deliveries) from 2022 to 2026 across the IPL, T20 Internationals, and Emerging Tournaments (Mens T20 Emerging Teams Asia Cup and Asia Cup Rising Stars), CRPI quantifies:
1. **Situational Impact:** Runs added or prevented relative to historical match par.
2. **Role Resilience:** Clutch elevation above baseline across crisis vs non-crisis states.
3. **Repeatability:** Consistency of match-to-match execution, penalizing volatile one-hit wonders.

---

## 2. The 14-Phase Research & Engineering Chronology

```
Phase 1: Foundational Framing & Scoping
   ↓
Phase 2: Data Engineering & State Reconstruction (826 Matches, Policy A)
   ↓
Phase 3: Pressure Identification (Continuous Q Index & Q >= 70.0 Crisis Percentile)
   ↓
Phase 4: Hierarchical Baseline Architecture (Role Par Modeling)
   ↓
Phase 5: Composite Scoring Formulation (Impact 60%, Resilience 20%, MAD -20%)
   ↓
Phase 6: Multi-Model Exploration & Empirical Bayes Shrinkage (Models A, B, C, D)
   ↓
Phase 6.1: Sensitivity Analysis & Leave-One-Competition-Out Stress Testing
   ↓
Phase 6.2: Statistical Challenge Audit & Independent Cross-Examination
   ↓
Phase 6.2.1: Mathematical Reconciliation & Precision Standardization
   ↓
Phase 6.2.2: Numerical Exception Closure & Multiplier Mapping Verification
   ↓
Phase 6.2.2.1: Population Clarification & Directional Variable Auditing
   ↓
Phase 6.2.2.2: Identity-Count Terminology & Set-Theoretic Disambiguation
   ↓
Phase 6.2.2.3: Final Model D-to-C Transformation Parity & Identity Verification
   ↓
Phase 6.2.3: Bootstrap Scoring Pipeline Integrity & Retention Denominator Audit
```

### Detailed Milestone Breakdown:

#### Phase 1: Foundational Framing & Mathematical Scoping
- Established the core definitions of cricket crisis leverage.
- Formulated the tri-component reliability framework: Situational Impact, Role Resilience, and Repeatability.

#### Phase 2: Data Engineering & Leverage Invariant Reconstruction
- Audited 883 total fixtures; quarantined 41 rain-shortened matches and 38 Super Over balls into separate governance layers.
- Formalized **Policy A**: 826 completed 20-over matches (195,210 regular legal deliveries).
- Decoupled bowling denominators to eliminate neutral extras dilution: $N_{\text{impact}} = N_{\text{legal}} - N_{\text{byes}}$.

#### Phase 3: High-Pressure Detection Architecture
- Formulated continuous match crisis index $Q \in [0, 100]$ based on required run rate, wickets remaining, boundary pressure, and death phase volatility.
- Established $Q \ge 70.0$ as the acute crisis threshold, isolating the top 30.8% deliveries (60,219 balls).

#### Phase 4: Hierarchical Expected-Performance Modeling
- Built expected par tables conditioned on innings, phase, wickets lost, and tactical role.
- Defined batting roles: Top Order, Middle Order, Finisher.
- Defined bowling roles: Powerplay Specialist, Middle Specialist, Death Specialist, Multi-Phase.

#### Phase 5: CRPI Scoring Architecture & Composite Weighting
- Standardized components via role-stratified $z$-scores to guarantee par parity across specialized positions.
- Locked component weights: **Impact 60%**, **Resilience 20%**, **Match MAD -20%**.
- Standardized raw composite score to Mean 50, Standard Deviation 10.

#### Phase 6: Sample Regularization & The Model C Lock
- Tested four candidate shrinkage architectures: Model A (unshrunk), Model B (global shrinkage), Model C (hierarchical Empirical Bayes shrinkage, $k_p=5.0$, uniform $m_{\text{tier}}=1.00$), and Model D (competition tier multipliers).
- Permanently locked **Model C** on mathematical parsimony: avoided double-adjusting competition tier effects already captured in Phase 3 baselines and prevented artificial compression of non-IPL players.

#### Phase 6.1: Sensitivity Analysis & Robustness Profiling
- Conducted parameter sweeps ($k_p \in [2.0, 10.0]$).
- Performed Leave-One-Competition-Out (LOCO) stress test on Matthew Wade, classifying him as Sample-Sensitive due to bilateral T20I concentration.

#### Phase 6.2 to Phase 6.2.2.3: Statistical Challenge Audits & Mathematical Reconciliations
- Successfully resolved edge cases in score-transformation equations, player-specific multiplier mappings, and identity counting.
- Reconciled candidate populations: exactly 600 discipline-specific identities, 457 distinct human players, and 143 shared identities across historical pools.

#### Phase 6.2.3: Bootstrap Scoring Integrity & Retention Denominator Audit
- Rewrote the 1,000-replicate match-level block bootstrap to unify completely with authoritative `src/crpi_scoring.py`.
- Conducted no-resampling identity test ($\Delta \le 7.11 \times 10^{-15}$).
- Disambiguated unconditional retention ($N=1,000$) from conditional retention ($N=\text{eligible}$), verifying Wade (76.1% uncond / 82.0% cond) and Sai Kishore (74.4% uncond / 92.3% cond).
- Executed full 136-test automated regression suite with 100% pass rate.

---

## 3. The 12 Authoritative Architectural Decisions

| ID | Decision Title | Phase | Adopted Choice | Core Mathematical & Tactical Rationale |
|:---:|---|:---:|---|---|
| **#1** | Primary Population Partition | Phase 2 | **Policy A (826 Completed Standard 20-Over Matches)** | Excluded 41 rain-shortened fixtures and Super Overs to prevent altered DLS resource curves from distorting situational baselines. |
| **#2** | Bowling Event Accounting | Phase 2 | **Net Bowling Deliveries ($N_{\text{legal}} - N_{\text{byes}}$)** | Prevented unearned dilution of bowling impact rates caused by neutral extras outside bowler control. |
| **#3** | Crisis Percentile Threshold | Phase 3 | **$Q \ge 70.0$ (Top 30.8% Acute Leverage)** | Empirically captures match-deciding phases while maintaining sufficient sample volume (60,219 balls). |
| **#4** | Standardization Stratification | Phase 4 | **Role-Stratified $Z$-Scores** | Benchmarks candidates against tactical role peers ($\mu_{\text{role}}, \sigma_{\text{role}}$) rather than pooled populations, protecting specialized roles. |
| **#5** | Tri-Component Weighting | Phase 5 | **Impact 60%, Resilience 20%, MAD -20%** | Prioritizes raw situational run production while rewarding clutch elevation and penalizing volatile single-game wonders. |
| **#6** | Primary Scoring Engine | Phase 6 | **Model C ($k_p = 5.0$, Uniform $m_{\text{tier}} \equiv 1.00$)** | Avoided double-penalizing non-IPL performers; preserved mathematical purity and cross-competition parity. |
| **#7** | Shrinkage Parameter Selection | Phase 6 | **$k_p = 5.0$ Deliveries Equivalent** | Strikes optimal empirical Bayesian balance between small-sample noise suppression and respecting peak performance. |
| **#8** | Dual-Output Framework | Phase 6 | **Point-Estimate (Output A) vs Reliability (Output B)** | Distinguishes pure mathematical scoring from bootstrap uncertainty, protecting decision-makers from unhedged tail risk. |
| **#9** | Bowling Resilience Sign | Phase 5 | **$\text{Resilience} = \text{base\_econ\_adj} - \text{hp\_econ} > 0$** | Positive values represent runs prevented per over relative to role par under extreme crisis conditions. |
| **#10** | Retention Denominator Disambiguation | Phase 6.2.3 | **Unconditional ($N=1000$) & Conditional ($N=\text{evals}$)** | Transparently separates whole-sample retention probability from conditional performance when qualification thresholds are satisfied. |
| **#11** | Policy on Auction Terminology | Phase 1 | **Strict Prohibition of Recruitment / Purse Language** | Strictly evaluates player performance and reliability, maintaining scientific objectivity. |
| **#12** | Model Governance & Selections Lock | Phase 6.2.3 | **Frozen Top 10 Batters & Top 10 Bowlers** | Officially preserves the 20 official point-estimate selections and their exact order without modification. |

---

## 4. Verification and Governance Attestation

The entire CRPI v3.8 research pipeline, scoring engine, bootstrap simulator, and dashboard interface have passed independent verification:
- **Automated Regression Tests:** 136 / 136 passed (100% pass rate in 129.9s).
- **Point Estimate Integrity:** 270 / 270 records match baseline point estimates with zero deviation.
- **Authoritative Attributions:** Verified across all reports, HTML publications, PDF outputs, and web applications.

---

*made by Ch Ramakrishna with Love*
