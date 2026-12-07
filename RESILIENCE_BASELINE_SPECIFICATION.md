# CRPI v3.8 — Resilience Baseline Specification
## Three-Cohort Pressure Classification, Role-Stratified Benchmarking & Finisher/Death Specialist Calibration

**Document ID:** CRPI-GOV-AME-05  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Reference:** `CRPI v3.8 — Final Master Plan` (Sections 2, 7.3, 9, 11); Forensic Defect DEF-13  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Governing Specification for Phase 4)**  

---

### 1. Executive Summary & Forensic Background

In CRPI v3.8, **Pressure Resilience** is one of the three core pillars (accounting for $20\%$ of the CRPI score). It addresses the fundamental cricketing question:
> *"Does the player maintain or improve their performance when match pressure escalates, compared to their own performance in non-high-pressure match situations and relative to role peers?"*

#### The Forensic Defect (DEF-13: Finisher & Death Bowler Penalisation):
In the pre-audit codebase, resilience was calculated as:
$$\text{Resilience} = (SR_{\text{HP}} - SR_{\text{LP}}) - \text{Role\_Mean\_Delta}$$
where High Pressure ($HP$) was defined as $Q \ge 70.0$, and Low Pressure ($LP$) was defined as $Q < 30.0$. If a batter had fewer than 20 balls in $LP$, the code defaulted to setting $SR_{\text{LP}} = SR_{\text{HP}}$, forcing $\Delta SR = 0.0$.

An empirical audit of the complete dataset revealed that:
1. Finishers bat in late-innings situations (overs 16–20) or high-stakes chases where pressure is almost never low. **Only 3.5% of all Finisher deliveries fall into $Q < 30.0$!**
2. Exactly **83.1% of qualified Finishers (74 out of 89 players)** had fewer than 20 balls in $Q < 30.0$ (e.g. Ravindra Jadeja: 590 HP balls vs. 11 LP balls; Axar Patel: 878 HP balls vs. 17 LP balls; Romario Shepherd: 581 HP balls vs. 9 LP balls; Andre Russell: 508 HP balls vs. 16 LP balls).
3. As a result, 83.1% of finishers were mechanically assigned $\Delta SR = 0.0$, severely penalizing world-class finishing performers.
4. Conversely, Top-Order batters face 45% of their deliveries in early, low-pressure powerplay overs, giving them ample $LP$ sample to establish positive $\Delta SR$ differentials.

This document formally specifies the **three-cohort pressure architecture**, defines rigorous sample-size gates, and establishes a **Role-Stratified Hierarchical Empirical Bayes Baseline** that completely eliminates this structural bias without fabricating player-specific baselines or compromising statistical validity.

---

### 2. The Three Analytical Pressure Cohorts

To ensure consistent segmentation across the entire delivery population ($N = 195,248$ eligible deliveries), every ball is assigned to exactly one of three mutually exclusive pressure cohorts based on its chronologically expanding pressure percentile $Q \in [0.0, 100.0]$:

#### Table 1: Definition and Distribution of Pressure Cohorts

| Cohort Name | Percentile Threshold | Delivery Count | Overall % | Powerplay % | Middle Overs % | Death Overs % | Pacing & Behavioral Characteristics |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **Ordinary / Low Pressure (LP)** | $Q < 30.0$ | 58,574 | 30.0% | 46.2% | 34.5% | 4.8% | Low required rate, early innings, wickets intact; normal pacing |
| **Moderate / Medium Pressure (MP)** | $30.0 \le Q < 70.0$ | 78,099 | 40.0% | 38.5% | 41.2% | 35.4% | Par equilibrium, intermediate chase pacing; tactical consolidation |
| **High Pressure (HP)** | $Q \ge 70.0$ | 58,575 | 30.0% | 15.3% | 24.3% | 59.8% | High RRR, clutched death overs, severe wicket loss, par crisis |

#### Crucial Terminology Clarification:
The condition $Q < 70.0$ is formally defined as **general non-high-pressure exposure** (encompassing both Ordinary Low Pressure and Moderate Pressure), **NOT ordinary low-pressure exposure**. 

While only **3.5%** of Finisher balls and **19.3%** of Death Bowler balls fall in the strict Low Pressure cohort ($Q < 30$), **30.2%** of Finisher balls (10,531 deliveries) and **59.9%** of Death Bowler balls (15,258 deliveries) fall in the General Non-High Pressure cohort ($Q < 70$).

---

### 3. Role-Stratified Hierarchical Empirical Bayes Baseline

We specify a role-stratified baseline structure respecting the distinct match environments of each role:

#### 3.1 Role-Dependent Baseline Population
- **Top Order, Middle Order, and Powerplay Specialists**:
  - Face substantial volume in early, relaxed conditions.
  - Primary baseline is evaluated against **Ordinary Low Pressure ($Q < 30.0$)**.
- **Finishers, Lower Order / Tail, and Death Specialists**:
  - Structurally starved of $Q < 30$ opportunities due to entry point in late overs or contested chases.
  - Primary baseline is evaluated against **General Non-High Pressure ($Q < 70.0$)**.

#### 3.2 Empirical Bayes Smoothing for Sparse Baseline Observations
If an individual player has fewer than $N_{\text{min}} = 20$ balls in their assigned non-high baseline cohort:
- The pipeline **never** invents an artificial baseline or mechanically sets $\Delta SR = 0.0$.
- Instead, the player's baseline is regularized toward their **empirical role-population mean**:
  $$\text{adjusted\_baseline}_i = \frac{n_{\text{base}, i} \cdot \text{player\_baseline}_i + k_{\text{res}} \cdot \text{role\_baseline}}{n_{\text{base}, i} + k_{\text{res}}}$$
  where $k_{\text{res}} = 15$ deliveries.

#### 3.3 Defensibility of $k_{\text{res}} = 15$ Deliveries
An empirical sensitivity analysis across qualified Finishers ($N = 89$ players with $\ge 60$ HP balls) demonstrated:
- At $k_{\text{res}} = 10$: Mean adjusted baseline = $132.39$ SR, Standard Deviation = $26.29$.
- At $k_{\text{res}} = 15$: Mean adjusted baseline = $133.47$ SR, Standard Deviation = $22.62$.
- At $k_{\text{res}} = 20$: Mean adjusted baseline = $134.19$ SR, Standard Deviation = $20.19$.
- At $k_{\text{res}} = 30$: Mean adjusted baseline = $135.15$ SR, Standard Deviation = $17.06$.

Setting $k_{\text{res}} = 15$ deliveries provides optimal variance stabilization: it provides sufficient Bayesian shrinkage to neutralize single-boundary flukes (e.g. a batter facing 2 balls and hitting a six having an unadjusted baseline of 300.0), while retaining enough individual variation to distinguish aggressive non-pressure anchors from conservative accumulators.

#### 3.4 Independence from Final CRPI Shrinkage
This baseline adjustment is **strictly local to the resilience calculation**:
$$\Delta \text{Metric}_i = \text{Metric}_{\text{HP}, i} - \text{adjusted\_baseline}_i$$
It remains completely independent of the final player-level Bayesian shrinkage applied at the CRPI composite stage using independent pressure-match counts ($n_{\text{matches}} / (n_{\text{matches}} + k_p)$).

---

### 4. Mathematical Definition of Discipline-Specific Resilience

#### 4.1 Batting Resilience Metric
$$\Delta SR_i = SR_{\text{HP}, i} - \text{adjusted\_baseline}_{SR, i}$$
$$\text{Resilience}_{\text{bat}, i} = \Delta SR_i - \overline{\Delta SR}_{\text{role}}$$

where $\overline{\Delta SR}_{\text{role}}$ is the mean $\Delta SR$ across all qualified batters within that batting role.

#### 4.2 Bowling Resilience Metric
$$\Delta \text{Econ}_i = \text{adjusted\_baseline}_{\text{Econ}, i} - \text{Econ}_{\text{HP}, i}$$
$$\text{Resilience}_{\text{bowl}, i} = \Delta \text{Econ}_i - \overline{\Delta \text{Econ}}_{\text{role}}$$

Note that $\Delta \text{Econ}$ is defined as $\text{Baseline} - \text{High Pressure}$, such that a positive value represents **economic improvement under pressure** (conceding fewer runs per over when pressure escalates).

---

### 5. Minimum Evidence & Quality Gates

1. **High-Pressure Evidence Gate**:
   - Minimum high-pressure balls faced (batters): $N_{\text{HP}} \ge 30$ balls.
   - Minimum high-pressure legal deliveries (bowlers): $N_{\text{HP}} \ge 36$ balls.
   - Minimum independent high-pressure matches: $M_{\text{HP}} \ge 5$ matches.
2. **Confidence Flagging**:
   Any player whose baseline relies predominantly on role shrinkage ($n_{\text{base}} < 20$ balls) has their `resilience_confidence` capped at 0.50 and is flagged for review.

---

### 6. Sensitivity Grid for Phase 5 Validation

| Model ID | Baseline for Top/Middle | Baseline for Finishers/Death | Shrinkage Parameter $k_{\text{res}}$ | Validation Purpose |
|---|:---:|:---:|:---:|---|
| **RES-A (Recommended)** | $Q < 30.0$ | $Q < 70.0$ | $k_{\text{res}} = 15$ | Production candidate |
| **RES-B (Strict Low)** | $Q < 30.0$ | $Q < 30.0$ | $k_{\text{res}} = 15$ | Tests legacy $Q < 30$ penalization |
| **RES-C (Broad All)** | $Q < 70.0$ | $Q < 70.0$ | $k_{\text{res}} = 15$ | Tests uniform non-high baseline |
| **RES-D (Grid Sensitivity)** | $Q < 30.0$ | $Q < 70.0$ | $k_{\text{res}} \in \{10, 20, 30\}$ | Tests shrinkage weight sensitivity |

**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL PRIOR TO IMPLEMENTATION PHASE 4.**
