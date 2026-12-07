# CRPI v3.8 — EXECUTIVE PRESENTATION
## Cricket Pressure Reliability Intelligence for High-Pressure Performance Evaluation
### Prepared for Rajasthan Royals Leadership & SupeRR Selector Strategy Group

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Author:** Ramakrishna Chitiprolu  
**Governing Architecture:** Model C ($k_p = 5.0$, Hierarchical Baselines, Dynamic Empirical Bayes Shrinkage)  
**Date:** November 2026  
**Status:** **OFFICIAL RELEASE — AUTHORIZED BY PROJECT OWNER**  

---

```
========================================================================================
                              EXECUTIVE SLIDE DECK OVERVIEW
========================================================================================
  Slide 01: Executive Summary & Strategic Mission
  Slide 02: The Core Problem: Why Traditional T20 Metrics Fail in Pressure
  Slide 03: The Architecture of CRPI v3.8: Three Pillars of Pressure Performance
  Slide 04: Ball-by-Ball Match-State Reconstruction & Pressure Quantification (Q >= 70)
  Slide 05: Expected-Performance Modeling & Explicit Decoupling of Batting/Bowling
  Slide 06: Role-Adjusted Resilience & Match-to-Match Repeatability MAD (impact units)
  Slide 07: Empirical Bayes Shrinkage & The Selection of Model C over Model D
  Slide 08: The Dual-Shortlist Framework (Output A vs Output B)
  Slide 09: Batting Output A — Point-Estimate Top 10 Rankings
  Slide 10: Batting Output B — Reliability-Qualified Evidence Shortlist
  Slide 11: Bowling Output A — Point-Estimate Top 10 Rankings
  Slide 12: Bowling Output B — Reliability-Qualified Evidence Shortlist
  Slide 13: 1,000-Replicate Bootstrap Uncertainty & Case Studies (Rabada & Wade)
  Slide 14: Temporal Stability, Scoring Inflation Drift & Robustness Sensitivity
  Slide 15: Critical Strategic Limitations & Rajasthan Royals Strategic Analytical Conclusions
========================================================================================
```

---

## SLIDE 01: Executive Summary & Strategic Mission

### The Mandate
Develop a rigorous, reproducible, and mathematically defensible rating system to identify the **10 most reliable batters** and **10 most reliable bowlers** under high match pressure across the global T20 landscape (2022–2026), directly serving Rajasthan Royals high-pressure player evaluation.

### Core Deliverables Achieved
1. **Primary Population Lock**: Standardized across 826 primary 20-over matches (195,210 deliveries) strictly excluding shortened rain fixtures from primary baselines.
2. **Explicit Batting/Bowling Decoupling**: Separate baselines for team runs, batter runs, and bowler-chargeable runs, ensuring neutral extras (byes, leg-byes) never distort bowling rates.
3. **Primary Model Lock (Model C, $k_p = 5.0$)**: Contextual hierarchical baselines combined with dynamic empirical Bayes shrinkage ($w_i = \frac{n_i}{n_i + 5.0}, CRPI_{\text{shrunk}, i} = w_i CRPI_{\text{raw}, i} + (1 - w_i) \mu_{\text{role}, i}$), eliminating heuristic league multipliers while ensuring parsimony.
4. **Dual-Shortlist Governance**: Full transparency separating pure point estimates from bootstrap-verified reliability tiers.
5. **Quality Gate Certification**: 118 / 118 automated tests passing across 10 active test modules (100% pass rate in 127.7s); full reproducibility across all 19 experimental datasets and 20 player dossiers.

---

## SLIDE 02: The Core Problem: Why Traditional T20 Metrics Fail in Pressure

### The Flaws of Conventional Metrics
- **Aggregate Strike Rates & Averages lie**: A strike rate of 150.0 compiled in low-leverage dead rubbers or garbage overs is valued identically to a strike rate of 150.0 in a 12-RPO run chase against elite death bowling.
- **Economy Rates ignore match state**: Conceding 9.00 RPO defending 140 in the powerplay is disastrous; conceding 9.00 RPO defending 12 runs off the final 2 overs is match-winning.
- **Sample-Size Neglect**: Traditional leaderboards are dominated by small-sample anomalies (e.g. 30 balls at 220 SR) that collapse upon regressional scrutiny.
- **Role Blindness**: Finishers and death bowlers operate in high-scoring environments; evaluating them against team-wide averages penalizes players who shoulder the hardest overs.

### How CRPI v3.8 Solves This
$$\text{CRPI measures situational performance relative to the exact historical baseline for that match state, adjusted for tactical role and sample certainty.}$$

---

## SLIDE 03: The Architecture of CRPI v3.8: Three Pillars of Pressure Performance

CRPI v3.8 evaluates high-pressure cricket along three orthogonal, standardized dimensions:

```
+---------------------------------------------------------------------------------------------------+
|                                 CRPI v3.8 SCORING ARCHITECTURE                                     |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|   1. PRESSURE IMPACT RATE (60% Weight)                                                            |
|      Net Situational Runs Added (Batting) or Prevented (Bowling) per 100 high-pressure balls.      |
|      Benchmarked delivery-by-delivery against hierarchical expected performance models.           |
|                                                                                                   |
|   2. ROLE-ADJUSTED RESILIENCE (20% Weight)                                                        |
|      Performance delta between crisis states (Q >= 70) and base states (Q < 30 or Q < 70),       |
|      benchmarked relative to the tactical role peer group. Measures true clutch acceleration.      |
|                                                                                                   |
|   3. MATCH-TO-MATCH REPEATABILITY MAD (-20% Weight)                                               |
|      Median Absolute Deviation (MAD) of player performance across independent matches.            |
|      Penalizes boom-or-bust volatile performers; rewards dependable, repeatable contributors.      |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
|   Empirical Bayes Sample Shrinkage (kp = 5.0): Regresses small samples toward role population mean|
|   Final Transformed Rating: CRPI_Score = clip(50.0 + 10.0 * CRPI_shrunk, 0, 100)                  |
+---------------------------------------------------------------------------------------------------+
```

---

## SLIDE 04: Ball-by-Ball Match-State Reconstruction & Pressure Quantification

### Pressure Index Calculation ($PI$)
Pressure is quantified at every delivery from ball-by-ball leverage, required run rate pressure, and wicket resource depletion:
- **Chasing Innings**:
  $$PI = \text{Leverage} \times \left( \frac{\text{Required Run Rate}}{\text{Par Economy}} \right) \times \left( \frac{10.0}{\text{Wickets in Hand} + 1.0} \right)$$
- **Defending Innings**:
  $$PI = \text{Leverage} \times \left( \frac{\text{Projected Score}}{\text{Par Score}} \right) \times \left( \frac{\text{Overs Remaining}}{\text{Wickets in Hand} + 1.0} \right)$$

### The High-Pressure Boundary ($Q \ge 70.0$)
- Deliveries are ranked by percentile within each competition-season cohort.
- Deliveries meeting $Q \ge 70.0$ represent the **crisis population**:
  - Total primary high-pressure deliveries: **60,219 balls** (30.8% of primary population).
  - Legal high-pressure deliveries: **57,369 balls**.
  - Direct bowling impact deliveries ($N_{\text{impact}} = N_{\text{legal}} - N_{\text{byes}}$): **56,328 balls**.

---

## SLIDE 05: Expected-Performance Modeling & Explicit Decoupling

### Hierarchical Fallback Lookups (DEC-02)
To eliminate overfitting while preserving context, baselines use hierarchical lookups with parent-mean smoothing ($k = 30$):
$$\text{Level 1: (Season, Tier, Innings, Phase, Wickets, Pressure)} \to \text{Level 2: (Tier, Phase, Wickets)} \to \text{Level 3: Phase Global}$$

### Complete Accounting of Delivery Types
| Delivery Event | Batter Impact | Bowler Direct Impact ($N_{\text{impact}}$) | Expected Baseline Applied |
|---|:---:|:---:|---|
| **Off the Bat (e.g. 4 runs)** | $+4.0 - \hat{E}_{\text{bat}}$ | $\hat{E}_{\text{bowl}} - 4.0$ | Expected batter runs & expected bowler runs |
| **No-Ball Boundary (4 runs)** | $+4.0 - \hat{E}_{\text{bat}}$ | $\hat{E}_{\text{bowl}} - 5.0$ (4 off bat + 1 penalty) | Full bowler accountability; no double counting |
| **Standard Wide (1 run)** | Not faced (0 impact) | $\hat{E}_{\text{bowl}} - 1.0 = -1.0$ run debit | Bowler charged; ball not in legal denominator |
| **Byes / Leg-Byes (e.g. 2 runs)** | $0.0 - \hat{E}_{\text{bat}}$ | **Neutral Extra (0 impact, excluded from $N_{\text{impact}}$)** | Bowler not penalized for fielding / wicketkeeping errors |

---

## SLIDE 06: Role-Adjusted Resilience & Match-to-Match Repeatability MAD (impact units)

### Role-Stratified Resilience (DEC-06)
A finisher cannot be benchmarked against a low-pressure powerplay, nor a death bowler against a powerplay spell:
- **Finishers & Death Specialists**: Benchmarked against ordinary conditions ($Q < 70.0$) to avoid sample extinction.
- **Top Order, Middle Order & Powerplay Specialists**: Benchmarked against relaxed conditions ($Q < 30.0$).
- **Role Prior Smoothing**: Blends individual baseline with role population mean for players with $< 20$ baseline balls ($k = 15.0$).
- **Resilience Formula**:
  - Batting: $\Delta\text{SR} = \text{SR}_{\text{HP}} - \text{SR}_{\text{Base, adj}}, \quad \text{Resilience}_{\text{bat}} = \Delta\text{SR} - \overline{\Delta}_{\text{Role, bat}}$ *(positive = strike-rate elevation)*.
  - Bowling: $\Delta\text{Econ} = \text{Economy}_{\text{Base, adj}} - \text{Economy}_{\text{HP}}, \quad \text{Resilience}_{\text{bowl}} = \Delta\text{Econ} - \overline{\Delta}_{\text{Role, bowl}}$ *(positive = runs prevented RPO)*.

### Match Repeatability via Median Absolute Deviation (MAD)
- Computes performance rate ($Added/100b$ or $Prevented/100b$) across matches with $\ge 5$ balls (batting) or $\ge 6$ balls (bowling).
- $$MAD_i = \operatorname{median}(|R_{i, m} - \operatorname{median}(R_{i})|)$$
- High MAD indicates extreme match variance (e.g. Shashank Singh at 102.55); low MAD indicates consistent dependability (e.g. Tristan Stubbs at 43.69, Sai Kishore at 17.74).

---

## SLIDE 07: Empirical Bayes Shrinkage & The Selection of Model C over Model D

### Why Model C ($k_p = 5.0$) Was Approved as Primary
Four candidate architectures were independently compared in Phase 5:
- **Model A**: Contextual baselines only.
- **Model B**: Contextual baselines + Competition Tier Multipliers ($m_{\text{tier}} \in [0.85, 1.00]$).
- **Model C**: Contextual baselines + Empirical Bayes Shrinkage ($w_i = \frac{n_i}{n_i + 5.0}, CRPI_{\text{shrunk}, i} = w_i CRPI_{\text{raw}, i} + (1 - w_i) \mu_{\text{role}, i}$).
- **Model D**: Contextual baselines + Competition Multipliers + Empirical Bayes Shrinkage.

### The Decisive Findings:
1. **Empirical Equivalence**: Model C and Model D share **$\rho = 0.99982$** and **10/10 identical Top-10 players** in both disciplines.
2. **Mathematical Cleanliness**: Model C avoids the mathematical flaw of Model D, where applying a discount multiplier ($m_{\text{tier}} < 1.0$) to negative scores compressed them toward zero, artificially flattering below-average performers in lower tiers.
3. **Parsimony**: Phase 3 baselines already condition on competition tier. Adding heuristic multipliers introduces double-counting risk.

---

## SLIDE 08: The Dual-Shortlist Framework (Output A vs Output B)

To ensure analytical integrity and prevent misleading player evaluation acquisitions, all deliverables distinguish two outputs:

```
+----------------------------------------------------------------------------------------------------+
|                                    THE DUAL-SHORTLIST FRAMEWORK                                     |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   OUTPUT A: POINT-ESTIMATE TOP 10                                                                  |
|   Pure, unadjusted leaderboard evaluated strictly on Model C formulas.                              |
|   Answers: "Who scored highest under the mathematical model across 2022-2026 historical data?"     |
|                                                                                                    |
|   OUTPUT B: RELIABILITY-QUALIFIED EVIDENCE SHORTLIST                                               |
|   Filters and annotates point estimates using 1,000-replicate bootstrap distributions.             |
|   Answers: "How much confidence should Rajasthan Royals place in this ranking at the selection table?"|
|   Stratifies candidates into:                                                                      |
|     - Strong Shortlist Evidence (High retention >=60%, compact CI, robust match sample)            |
|     - Moderate Shortlist Evidence (Retention 30-59%, solid median rank <=18, reliable spine)       |
|     - Sample-Sensitive (High retention but wide CI or thin match exposure <20 matches)             |
|     - Fragile Point Estimate (Retention <25%, large median rank displacement >=25)                 |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## SLIDE 09: Batting Output A — Point-Estimate Top 10 Rankings

*Evaluated on Model C ($k_p = 5.0$, uniform $m_{\text{tier}} \equiv 1.00$) across 129 qualified batters.*

| Rank | Player Name | Tactical Role | CRPI Score | Impact (runs added per 100 balls) | Resilience (strike-rate points) | Repeatability MAD (impact units) | HP Matches | HP Balls Faced | Model D Score (Sens.) |
|:---:|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **#1** | **Matthew Wade** | Finisher | **61.30** | +63.20 | +43.16 | 51.99 | 16 | 208 | 60.73 (#1) |
| **#2** | **Tim David** | Finisher | **59.39** | +53.97 | -3.29 | 47.82 | 46 | 520 | 59.19 (#2) |
| **#3** | **Naman Dhir** | Top Order | **59.27** | +61.26 | +42.83 | 72.09 | 22 | 234 | 59.15 (#3) |
| **#4** | **Namboori Tilak Varma** | Middle Order | **58.79** | +38.11 | +46.82 | 63.92 | 52 | 873 | 58.63 (#4) |
| **#5** | **Tristan Stubbs** | Finisher | **58.07** | +36.78 | +14.46 | 43.69 | 42 | 557 | 57.94 (#5) |
| **#6** | **Shashank Singh** | Finisher | **57.90** | +58.95 | +24.04 | 102.55 | 30 | 376 | 57.90 (#6) |
| **#7** | **Suryakumar Yadav** | Middle Order | **57.03** | +37.64 | +0.80 | 41.38 | 44 | 578 | 56.95 (#7) |
| **#8** | **Ashutosh Sharma** | Finisher | **56.56** | +32.30 | +13.89 | 48.94 | 25 | 296 | 56.54 (#8) |
| **#9** | **Andre Russell** | Finisher | **56.34** | +42.83 | -7.84 | 63.85 | 42 | 502 | 56.25 (#9) |
| **#10** | **David Miller** | Middle Order | **56.04** | +26.06 | +32.89 | 54.57 | 55 | 652 | 55.94 (#10) |

---

## SLIDE 10: Batting Output B — Reliability-Qualified Evidence Shortlist

*Annotating point estimates with 1,000-replicate bootstrap uncertainty and objective governance tiers.*

| Reliability Tier | Player Name | Point Rank | Median Rank | 90% Rank Interval | Top-10 Retention | HP Matches | Key Analytical Caveat & Sample Limitation |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **Moderate Shortlist Evidence** | **Naman Dhir** | #3 | **6.0** | **[1.0, 37.1]** | **69.4%** | 22 | Elite crisis SR; compact rank interval; classified Moderate due to 22 matches (< 25 strict threshold for Strong). |
| **Moderate Evidence** | **Tilak Varma** | #4 | **11.0** | **[2.0, 32.0]** | **48.5%** | 52 | **Primary Spine Target**: 873 balls of multi-year crisis resilience; massive sample across 546 IPL balls. |
| **Moderate Evidence** | **Tim David** | #2 | **15.0** | [2.0, 64.0] | **38.9%** | 46 | Raw boundary power; baseline strike rate already high; repeatable death execution. |
| **Moderate Evidence** | **Shashank Singh** | #6 | **15.0** | [1.0, 61.0] | **38.9%** | 30 | Generational 2024 IPL run; high match MAD (102.55) indicates volatility. |
| **Moderate Evidence** | **Tristan Stubbs** | #5 | **17.0** | [3.0, 59.0] | **32.3%** | 42 | Exceptional consistency (MAD 43.69); reliable death-overs executor. |
| **Sample-Sensitive** | **Matthew Wade** | #1 | **5.0** | **[1.0, 127.0]** | **76.9%** | 16 | **High Tail Risk**: 100% of pressure balls from bilateral T20Is (108 in 2022 bilateral T20Is, 0 in 2022 T20 WC, 0 in IPL); wide tail [1, 127]. |
| **Fragile Estimate** | **Suryakumar Yadav** | #7 | **23.0** | [5.0, 64.1] | **16.0%** | 44 | Clustered in dense talent shoulder; negative crisis delta (-0.22). |
| **Fragile Estimate** | **Andre Russell** | #9 | **30.0** | [3.0, 96.0] | **21.4%** | 42 | Extreme boundary dependence; vulnerable under ball-by-ball containment. |
| **Fragile Estimate** | **David Miller** | #10 | **26.0** | [6.0, 73.1] | **14.7%** | 55 | High-volume replacement level; 2022 title campaign was primary rating anchor. |
| **Fragile Estimate** | **Ashutosh Sharma** | #8 | **34.0** | [6.0, 92.0] | **12.8%** | 25 | Modest sample size (25m); high rank dispersion across resamples. |

---

## SLIDE 11: Bowling Output A — Point-Estimate Top 10 Rankings

*Evaluated on Model C ($k_p = 5.0$, uniform $m_{\text{tier}} \equiv 1.00$) across 141 qualified bowlers.*

| Rank | Player Name | Tactical Role | CRPI Score | Impact (runs prevented per 100 direct balls) | Resilience (runs prevented RPO vs base) | Repeatability MAD (impact units) | HP Matches | HP Legal Balls | Model D Score (Sens.) |
|:---:|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **#1** | **Sai Kishore** | Middle Specialist | **61.91** | +58.31 | +2.71 RPO | 17.74 | 13 | 166 | 61.67 (#1) |
| **#2** | **Akeal Hosein** | Multi-Phase | **60.53** | +49.90 | +2.35 RPO | 79.97 | 33 | 276 | 60.08 (#2) |
| **#3** | **Abrar Ahmed** | Middle Specialist | **60.28** | +61.03 | +2.17 RPO | 80.06 | 26 | 308 | 59.77 (#3) |
| **#4** | **Sunil Narine** | Middle Specialist | **59.25** | +41.54 | +2.33 RPO | 58.73 | 34 | 448 | 59.25 (#4) |
| **#5** | **Mohammad Nawaz** | Middle Specialist | **58.78** | +50.04 | +1.35 RPO | 64.12 | 23 | 253 | 58.34 (#5) |
| **#6** | **Sufiyan Muqeem** | Middle Specialist | **58.54** | +57.25 | +0.30 RPO | 58.47 | 16 | 232 | 57.84 (#6) |
| **#7** | **Mahedi Hasan** | Multi-Phase | **57.83** | +22.42 | +1.93 RPO | 43.02 | 25 | 233 | 57.44 (#8) |
| **#8** | **Kagiso Rabada** | Powerplay Specialist | **57.74** | +4.58 | +1.16 RPO | 74.91 | 42 | 350 | 57.65 (#7) |
| **#9** | **Jamie Overton** | Middle Specialist | **57.54** | +27.73 | +3.99 RPO | 63.93 | 18 | 239 | 57.30 (#9) |
| **#10** | **Mohit Sharma** | Death Specialist | **56.67** | +26.56 | +1.05 RPO | 75.15 | 24 | 292 | 56.67 (#10) |

---

## SLIDE 12: Bowling Output B — Reliability-Qualified Evidence Shortlist

*Annotating point estimates with 1,000-replicate bootstrap uncertainty and objective governance tiers.*

| Reliability Tier | Player Name | Point Rank | Median Rank | 90% Rank Interval | Top-10 Retention | HP Matches | Key Analytical Caveat & Sample Limitation |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **Strong Evidence** | **Abrar Ahmed** | #3 | **5.0** | **[1.0, 17.0]** | **85.0%** | 26 | **Highest Bootstrap Retention**: 85.0% retention; exceptional middle-overs choke. |
| **Strong Evidence** | **Sunil Narine** | #4 | **8.0** | **[2.0, 23.0]** | **62.7%** | 34 | **Premier Control Anchor**: 448 IPL pressure balls; 100% IPL exposure; elite economy. |
| **Strong Evidence** | **Akeal Hosein** | #2 | **7.0** | **[1.0, 32.0]** | **66.9%** | 33 | Elite multi-phase spinner; 0 byes conceded; operates in powerplay and middle overs. |
| **Moderate Evidence** | **Mohammad Nawaz** | #5 | **10.0** | [1.0, 56.0] | **52.7%** | 23 | Strong middle-overs run-prevention; solid median rank of #10. |
| **Moderate Evidence** | **Jamie Overton** | #9 | **11.0** | [2.0, 55.1] | **46.8%** | 18 | Highest resilience among bowlers (+3.99 RPO); effective middle-overs enforcer. |
| **Moderate Evidence** | **Mahedi Hasan** | #7 | **16.0** | [4.0, 50.0] | **30.6%** | 25 | Highly economical multi-phase option; low MAD (43.02); modest raw strike rate. |
| **Moderate Evidence** | **Kuldeep Yadav** | **#11** | **14.0** | **[2.0, 54.1]** | **36.9%** | 54 | **Top Alternative Outside Top 10**: 54 matches, 412 balls; high-volume wicket taker. |
| **Sample-Sensitive** | **Sai Kishore** | #1 | **4.0** | **[1.0, 145.0]** | **75.9%** | 13 | **High Tail Risk**: 13 matches (166 balls); exceptional impact but wide tail. |
| **Sample-Sensitive** | **Sufiyan Muqeem** | #6 | **10.0** | [1.0, 106.2] | **51.4%** | 16 | High raw impact rate (+57.25); small sample (16m, 232b) creates wide interval. |
| **Fragile Estimate** | **Mohit Sharma** | #10 | **26.0** | [4.0, 98.0] | **19.3%** | 24 | Hardest phase (death overs); high economy variance causes low retention. |
| **Fragile Estimate** | **Kagiso Rabada** | #8 | **45.0** | **[11.0, 107.0]** | **4.4%** | 42 | **PHASE MISMATCH ARTIFACT**: Classified PP specialist; true median rank is #45.0. |

---

## SLIDE 13: 1,000-Replicate Bootstrap Uncertainty & Case Studies

### Case Study A: The Kagiso Rabada Distortion
- **The Surface Number**: Ranked **#8** on Model C point estimate (57.74).
- **The Bootstrap Reality**: Across 1,000 match-level resamples, his median rank is **#45.0**, his mean rank is **#50.5**, and he enters the Top 10 in only **44 of 1,000 draws (4.4%)**.
- **The Technical Defect**: Classified as a *Powerplay Specialist* based on overall career overs (56.8% in PP). However, in high pressure, **85.8% of his deliveries occurred in the Death (192b) and Middle (108b)**. Benchmarking him against low-pressure powerplay economy (~7.2 RPO) created an artificial delta that collapsed under match resampling.
- **Player Evaluation Verdict**: **DO NOT EVALUATE AS A TOP-TIER CLUTCH DEATH BOWLER BASED ON POINT RANK.**

### Case Study B: The Abrar Ahmed Anchor
- **The Surface Number**: Ranked **#3** on Model C point estimate (60.28).
- **The Bootstrap Reality**: Across 1,000 resamples, his median rank is **#5.0**, his 90% confidence interval is tightly bounded at **[1.0, 17.0]**, and he retains Top 10 status in **850 of 1,000 draws (85.0%)**.
- **The Underlying Skill**: Concedes only 6.18 RPO in high-pressure middle overs while taking 23 wickets in 308 balls.
- **Player Evaluation Verdict**: **HIGHEST-CONFIDENCE TARGET IN THE GLOBAL BOWLING POOL.**

---

## SLIDE 14: Temporal Stability, Scoring Inflation Drift & Robustness Sensitivity

### 1. Cumulative Expanding Windows vs Single Seasons
- **Methodological Population Disclosure**:
  - **Official Retrospective Population (2022–2026)**: All official Model C primary rankings and 1,000-replicate bootstrap stability profiles use the full 826-match dataset (195,210 deliveries).
  - **Historical Training Partition (2022–2024)**: 3-year partition used strictly for out-of-time backtesting against held-out future seasons (2025 alone and 2026 alone).
- **Single-Season Out-of-Time Backtesting** (Trained on 2022–2024 historical partition):
  - 2025 alone: $\rho = +0.15$ (Batting), $\rho = +0.03$ (Bowling).
  - 2026 alone: $\rho = -0.16$ (Batting), $\rho = +0.01$ (Bowling).
  - *Analytical Truth*: A single season yields only 20–45 pressure balls per player. At this micro-sample scale, binomial event noise completely dominates player ranking. Single-year snapshots are unviable for high-stakes evaluation.
- **Cumulative Multi-Season Stability** (Multi-Year Accumulation across 2022–2026):
  - 2022–2024 vs 2022–2025: $\rho = \mathbf{0.87}$ (Batting), $\rho = \mathbf{0.86}$ (Bowling).
  - 2022–2025 vs 2022–2026: $\rho = \mathbf{0.89}$ (Batting), $\rho = \mathbf{0.93}$ (Bowling).
  - *Analytical Truth*: CRPI successfully extracts genuine, persistent pressure reliability once multi-year samples accumulate across the full 826-match population.

### 2. Scoring Inflation Drift
- Expected runs per ball shifted from $-0.001$ in 2022 to $+0.107$ in 2026, reflecting global T20 run acceleration.
- Because baselines are dynamically conditioned on competition-season cohorts, CRPI completely absorbs league-wide inflation without leakage.

---

## SLIDE 15: Critical Strategic Limitations & Rajasthan Royals Strategic Analytical Conclusions

### Four Mandatory Limitations for Franchise Leadership
1. **Historical Description, Not Future Guarantee**: CRPI measures historical delivery-by-delivery reliability under pressure between 2022 and 2026. It is not an unconditional guarantee of future performance.
2. **Dense Batting Shoulder**: Batters ranked #7 through #20 are separated by less than 1.87 rating points. Small sample shifts cause major rank churn in this tier.
3. **Phase Specialization Nuance**: Bowlers operating exclusively in middle overs (Narine, Abrar) face lower scoring baselines than death specialists (Mohit Sharma). Never deploy a middle specialist at the death based on CRPI score alone.
4. **Domestic vs International Crossover**: All 208 of Matthew Wade's pressure balls were faced in T20 Internationals (mostly in Australia); assess venue translation before squad selection.

### Final Player Evaluation Room Action Plan
- **Primary Batting Targets**: Target **Tilak Varma** as the multi-year domestic spine anchor and **Naman Dhir** as the high-ceiling clutch aggressor.
- **Primary Bowling Targets**: Aggressively pursue **Abrar Ahmed** (spin choke) and **Sunil Narine** (IPL control). Value **Kuldeep Yadav** as the proven high-volume alternative.
- **Red Flags**: Exercise analytical caution on **Kagiso Rabada** as a death specialist or **Matthew Wade** without acknowledging their bootstrap volatility.
