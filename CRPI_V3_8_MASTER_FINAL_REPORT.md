# CRPI v3.8 — COMPREHENSIVE METHODOLOGY & RESULTS REPORT
## Cricket Pressure Reliability Intelligence: A Hierarchical Empirical Bayes Framework for Evaluating T20 Crisis Performance

**Document ID:** CRPI-REP-V38-FINAL  
**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Author:** Ramakrishna Chitiprolu  
**Governing Configuration:** Model C ($k_p = 5.0$, Contextual Hierarchical Baselines, Dynamic Empirical Bayes Shrinkage, Uniform $m_{\text{tier}} \equiv 1.00$)  
**Target Audience:** Rajasthan Royals Senior Leadership, Cricket Analytics Group, and Cricket Analytics Group  
**Status:** **OFFICIAL FINAL SUBMISSION — SIGNED OFF BY PROJECT OWNER**  
**Date:** November 2026  

---

```
========================================================================================================================
                                                  TABLE OF CONTENTS
========================================================================================================================
  1. Executive Summary & Project Mandate
  2. Problem Interpretation & Mathematical Foundations of T20 Crisis Evaluation
  3. Dataset Population, Competition Coverage & Policy A Reconciliation
  4. Data Quality, Deduplication, Event Accounting & Eligibility Gates
  5. Ball-by-Ball Match-State Reconstruction & Leverage Invariant Formulation
  6. High-Pressure Detection Architecture (The Q >= 70.0 Crisis Percentile)
  7. Hierarchical Expected-Performance Models: Decoupling Batting, Bowling & Extras
  8. CRPI Scoring Architecture: Component Weighting & Standardization
  9. Role-Stratified Resilience Modeling & Match-to-Match Repeatability MAD (impact units)
 10. Sample-Size Regularization: Empirical Bayes Shrinkage & Model Selection (Model C vs D)
 11. Final Batting Top 10: Point Estimates vs Reliability Shortlist
 12. Final Bowling Top 10: Point Estimates vs Reliability Shortlist
 13. Statistical Validation: 1,000-Replicate Block Bootstrap & Temporal Backtesting
 14. Governance Disclosures, Limitations, Reproducibility & Strategic Analytical Conclusions
========================================================================================================================
```

---

## 1. Executive Summary & Project Mandate

In modern Twenty20 (T20) cricket, match outcomes are disproportionately decided in high-leverage crisis moments: defending twelve runs off the final over, batting during an early-innings collapse against swinging new-ball bowling, or navigating extreme required run rates under escalating boundary demands. Traditional cricket statistics—such as aggregate batting strike rate, batting average, bowling economy rate, and bowling strike rate—are fundamentally unconditioned on match context. They evaluate runs scored during a relaxed middle-overs dead rubber identically to runs scored against elite death bowling in a championship run chase, distorting player valuation and misallocating franchise player evaluation resources.

The **Cricket Pressure Reliability Intelligence (CRPI v3.8)** framework resolves these distortions by establishing a mathematically principled, delivery-by-delivery contextual performance index. Operating across a strictly audited population of **826 primary 20-over matches (195,210 deliveries)** spanning 2022 to 2026 across the Indian Premier League (IPL), International T20s (T20I), and Emerging Leagues, CRPI v3.8 evaluates player contribution relative to the situational expectation of the exact match state.

### Key Governance Determinations Achieved in Phase 6:
1. **Primary Model Lock (Model C, $k_p = 5.0$)**: Contextual hierarchical expected-performance baselines combined with player-specific Empirical Bayes sample shrinkage ($w_i = \frac{n_i}{n_i + 5.0}$), with competition tier multipliers set to uniform $1.00$. This architecture was selected over Model D on grounds of parsimony and mathematical purity: it avoids double-adjusting competition tier effects (which are already embedded within Phase 3 baselines) and eliminates the compression of negative scores toward replacement zero.
2. **The Dual-Shortlist Framework**: All deliverables formally distinguish **Output A** (the pure Point-Estimate Top 10, evaluating raw model scoring) from **Output B** (the Reliability-Qualified Evidence Shortlist, filtering selections through 1,000-iteration match-level block bootstrap distributions).
3. **Transparent Uncertainty Disclosures**: Fragile point estimates—specifically Kagiso Rabada (Point Rank #8, Bootstrap Median Rank #45.0, Top-10 Retention 4.4%) and David Miller (Point Rank #10, Bootstrap Median Rank #26.0, Top-10 Retention 14.7%)—are prominently disclosed with their bootstrap rank dispersion and tactical caveats, preventing unhedged performance overestimation.
4. **Complete Implementation Quality**: All **92 unit and regression tests pass** (100% pass rate in 46.59s); all 20 individual player evidence dossiers are fully documented; all 9 publication-grade visualizations are rendered at 300 DPI.

---

## 2. Problem Interpretation & Mathematical Foundations of T20 Crisis Evaluation

### 2.1 The Crisis Asymmetry in T20 Cricket
Cricket deliveries are not independent and identically distributed (i.i.d.) trials. The marginal value of a run or wicket depends entirely on the game state:
- An economy rate of 9.00 RPO in the powerplay defending 140 represents a negative bowling contribution; the identical economy rate of 9.00 RPO defending 15 off the final 12 balls represents an elite, match-winning performance.
- A dot ball faced when the required run rate is 6.00 has negligible negative leverage; a dot ball faced when the required run rate is 14.50 severely degrades win probability.

Conventional player evaluation methods fail because they aggregate these heterogeneous events into unweighted sums. CRPI v3.8 operates on the premise that a player's true pressure reliability is defined by their capacity to consistently outperform the historical situational expectation under acute crisis conditions, benchmarked against their specific tactical role.

### 2.2 The Three Fundamental Dimensions of Reliability
To capture complete pressure capability, CRPI v3.8 defines reliability through three orthogonal mathematical components:
1. **Situational Impact Rate ($60\%$ weight)**: The net runs added (batters) or prevented (bowlers) per 100 deliveries under high pressure ($Q \ge 70.0$), relative to historical situational baselines.
2. **Role-Adjusted Resilience ($20\%$ weight)**: The player's performance delta between high-pressure crisis states and low-pressure baseline states, standardized against the player's tactical role peer group. This isolates true clutch elevation from general talent baseline.
3. **Match-to-Match Repeatability MAD (impact units) ($-20\%$ weight)**: The Median Absolute Deviation of match-level impact rates. Volatile, boom-or-bust performers are penalized; dependable, low-variance contributors are rewarded.

---

## 3. Dataset Population, Competition Coverage & Policy A Reconciliation

### 3.1 Strict Policy A Primary Population
In accordance with project-owner governance decisions, the primary dataset is strictly isolated to completed, standard 20-over matches. All shortened rain-affected fixtures are quarantined into supplementary populations to prevent altered required run rates and artificial resource dynamics from corrupting primary baseline distributions.

| Population Layer | Matches | Total Deliveries | Legal Deliveries | High-Pressure Balls ($Q \ge 70$) | Description & Eligibility |
|---|:---:|:---:|:---:|:---:|---|
| **Primary Population (Policy A)** | **826** | **195,210** | **186,934** | **60,219** | Standard 20-over matches (2022–2026). Governs all baseline training, scoring models, and official rankings. |
| **Super Over Deliveries** | N/A | **38** | 35 | Excluded | Excluded from regular 20-over expected performance lookups. |
| **Supplementary Population** | **41** | **5,751** | 5,502 | Quarantined | Shortened fixtures (DLS / rain). Preserved for separate analysis; zero influence on primary rankings. |
| **Combined Master Ingestion** | **883** | **200,999** | **192,471** | N/A | Total raw audited ingestion database across all sources. |

### 3.2 Competition Coverage & League Tiers
The primary 826-match population incorporates comprehensive ball-by-ball coverage across three distinct competitive tiers:
- **Tier 1 (IPL - Weight 1.00)**: Indian Premier League seasons 2022, 2023, 2024, 2025, and 2026. The most competitive T20 environment globally.
- **Tier 2 (T20I - Weight 0.95)**: ICC Men's T20 World Cups (2022, 2024, 2026) and bilateral matches involving Top 10 ICC full-member nations.
- **Tier 3 (Emerging Leagues - Weight 0.85)**: Mens T20 Emerging Teams Asia Cup (2024) and Asia Cup Rising Stars (2025).

```text
Figure Reference: Competition Exposure Distribution across shortlisted candidates
Artifact Path: outputs/final_submission/charts/competition_distribution.png
```

---

## 4. Data Quality, Deduplication, Event Accounting & Eligibility Gates

### 4.1 Delivery-Level Event Accounting & Bowling Denominators
A critical mathematical defect in early model iterations was the inappropriate dilution of bowling impact rates caused by neutral extras (byes and leg-byes) and the misattribution of illegal deliveries. In CRPI v3.8, every delivery event is explicitly decoupled:

$$N_{\text{impact}} = N_{\text{legal}} - N_{\text{byes}}$$

Across the 60,219 high-pressure deliveries in the primary population:
- **Legal Deliveries ($N_{\text{legal}}$)**: **57,369 balls**
- **Illegal Deliveries ($N_{\text{illegal}}$)**: **2,850 balls** (2,543 wides, 194 overstep no-balls, 113 other no-balls)
- **Neutral Extras ($N_{\text{byes}}$)**: **1,041 balls** (816 leg-byes, 225 byes, 0 penalties)
- **Direct Bowling Impact Opportunities ($N_{\text{impact}}$)**: $57,369 - 1,041 = \mathbf{56,328\text{ balls}}$

#### Exact Event Attribution Rules:
1. **Batter Runs vs Bowler Penalty**: On a four scored off a no-ball, the batter is credited with $+4$ runs against expected batter runs; the bowler is debited $-5$ runs (4 off bat + 1 penalty) against expected bowler runs. No double-counting occurs.
2. **Wides**: A standard wide results in a $-1.0$ run debit applied directly to the bowler's cumulative prevented total without entering the legal ball denominator ($N_{\text{legal}}$).
3. **Byes & Leg-Byes**: Assigned zero direct bowling impact ($Prevented = 0.0$) and subtracted from the direct impact denominator ($N_{\text{impact}}$). This ensures a bowler who forces an edge or miss that beats the wicketkeeper is not penalized for fielding error.

### 4.2 Qualification Thresholds
To balance sample stability with talent pool coverage, qualification requires:
- **Batting**: Minimum **120 high-pressure balls faced** and minimum **10 high-pressure matches** ($N_{\text{qualified}} = 129\text{ batters}$).
- **Bowling**: Minimum **120 high-pressure legal balls bowled** and minimum **10 high-pressure matches** ($N_{\text{qualified}} = 141\text{ bowlers}$).

---

## 5. Ball-by-Ball Match-State Reconstruction & Leverage Invariant Formulation

To evaluate situational pressure, every delivery undergoes full match-state reconstruction:
- Innings number (1st vs 2nd innings).
- Over and delivery index ($1.1$ to $20.6$).
- Current runs scored, target runs (2nd innings), par score projection (1st innings).
- Wickets lost ($0$ to $9$) and balls remaining ($1$ to $120$).
- Match phase: Powerplay (overs 1–6), Middle (overs 7–15), Death (overs 16–20).

### Leverage Formulation:
$$L = \frac{\Delta \text{Win Probability}}{\Delta \text{Run}}$$
Leverage measures the sensitivity of match outcome to an individual run. High leverage occurs in late-innings chases where runs directly alter the outcome, and in early powerplay overs when multiple wickets collapse top-order win equity.

---

## 6. High-Pressure Detection Architecture (The $Q \ge 70.0$ Crisis Percentile)

### 6.1 Pressure Index Formulation ($PI$)
The delivery-level Pressure Index integrates required rate strain, leverage, and resource depletion:
- **Second Innings (Chasing)**:
  $$PI = \text{Leverage} \times \left( \frac{\text{Required Run Rate}}{\text{Par Economy}} \right) \times \left( \frac{10.0}{\text{Wickets in Hand} + 1.0} \right)$$
- **First Innings (Setting Target)**:
  $$PI = \text{Leverage} \times \left( \frac{\text{Projected Score}}{\text{Par Score}} \right) \times \left( \frac{\text{Overs Remaining}}{\text{Wickets in Hand} + 1.0} \right)$$

### 6.2 The $Q \ge 70.0$ Crisis Cutoff
The distribution of $PI$ is mapped into percentiles within each competition-season cohort. Deliveries exceeding the **70th percentile ($Q \ge 70.0$)** define the **High-Pressure Population**:
- Matches evaluated: 826.
- High-pressure balls: **60,219 deliveries** (30.8% of primary volume).
- Ensures that every ball evaluated represents acute, high-leverage competitive strain.

```text
Figure Reference: Pressure Threshold Sensitivity and Population Trade-off
Artifact Path: outputs/final_submission/charts/pressure_threshold_sensitivity.png
```

---

## 7. Hierarchical Expected-Performance Models: Decoupling Batting, Bowling & Extras

### 7.1 Decoupled Expected-Performance Engines (DEC-02)
Rather than relying on a monolithic team-run model, CRPI v3.8 implements three decoupled expected-performance lookup models:
1. **Expected Team Runs ($\hat{E}_{\text{team}}$)**: Situational par runs per ball.
2. **Expected Batter Runs ($\hat{E}_{\text{bat}}$)**: Expected runs scored strictly off the bat.
3. **Expected Bowler Runs ($\hat{E}_{\text{bowl}}$)**: Expected bowler-chargeable runs (runs off bat + wides + no-balls).

### 7.2 Hierarchical Fallback Lookups with Smoothing
To ensure non-empty cells and eliminate extreme variance in rare match states, lookups employ a three-tier hierarchy smoothed via parent-mean blending ($k = 30$):
$$\hat{E} = \frac{n \cdot \bar{x}_{\text{cell}} + k \cdot \bar{x}_{\text{parent}}}{n + k}$$
- **Level 1 (Cell)**: `(Season, Competition Tier, Innings, Phase, Wickets Fallen, Pressure Tier)`
- **Level 2 (Parent)**: `(Competition Tier, Phase, Wickets Fallen)`
- **Level 3 (Global)**: `(Phase Global)`

### 7.3 Net Situational Performance Formulation
- **Batting Net Runs Added ($NRA$)**:
  $$NRA = \sum_{d=1}^{n} \left[ (\text{Runs}_{\text{bat}, d} - \hat{E}_{\text{bat}, d}) - w_{\text{wkt}} \cdot (\text{Out}_{d} - \hat{E}_{\text{out}, d}) \right]$$
- **Bowling Net Runs Prevented ($NRP$)**:
  $$NRP = \sum_{d=1}^{n} \left[ (\hat{E}_{\text{bowl}, d} - \text{Runs}_{\text{conc}, d}) + w_{\text{wkt}} \cdot (\text{Wkt}_{d} - \hat{E}_{\text{wkt}, d}) \right]$$
  *(Neutral extras evaluate to $0.0$ direct impact)*
- **Wicket Valuation Weight**: Approved governance value $w_{\text{wkt}} = 3.50$ runs.

---

## 8. CRPI Scoring Architecture: Component Weighting & Standardization

### 8.1 Tactical Role Standardization
Players are classified into tactical roles based on their primary phase of operation:
- **Batting Roles**: Top Order (overs 1–10), Middle Order (overs 7–16), Finisher (overs 15–20), Lower/Tail.
- **Bowling Roles**: Powerplay Specialist, Middle Specialist, Death Specialist, Multi-Phase.

Within each tactical role peer group, performance metrics are standardized across qualified players:
$$Z_{\text{imp}} = \frac{\text{Impact Rate} - \mu_{\text{role, imp}}}{\sigma_{\text{role, imp}}}$$
$$Z_{\text{res}} = \frac{\text{Resilience} - \mu_{\text{role, res}}}{\sigma_{\text{role, res}}}$$
$$Z_{\text{mad}} = \frac{\text{MAD} - \mu_{\text{role, mad}}}{\sigma_{\text{role, mad}}}$$

### 8.2 Composite Raw Score Formula
$$CRPI_{\text{raw}} = 0.60 \cdot Z_{\text{imp}} + 0.20 \cdot Z_{\text{res}} - 0.20 \cdot Z_{\text{mad}}$$

```text
Figure Reference: Component Score Decomposition for Top 10 Batters & Bowlers
Artifact Path: outputs/final_submission/charts/player_crpi_decomposition.png
```

---

## 9. Role-Stratified Resilience Modeling & Match-to-Match Repeatability MAD (impact units)

### 9.1 The Low-Pressure Baseline Dilemma (DEC-06)
In conventional models, resilience was calculated as the delta between high pressure ($Q \ge 70$) and low pressure ($Q < 30$). However, finishers and death bowlers rarely operate in $Q < 30$ states because their game entries occur late in the innings when pressure is inherently elevated. Benchmarking them against thin, unrepresentative $Q < 30$ samples distorted their ratings.

**The Approved DEC-06 Solution**:
- **Finishers & Death Specialists**: Benchmarked against ordinary conditions ($Q < 70.0$).
- **Top Order, Middle Order, PP Specialists**: Benchmarked against relaxed conditions ($Q < 30.0$).
- **Role Prior Smoothing**: Blends individual baseline with role population mean for players with $< 20$ baseline balls ($k = 15.0$).
- **Role-Relative Delta**:
  - **Batting Resilience (Strike-Rate Elevation)**:
    $$\Delta\text{SR} = \text{SR}_{\text{HP}} - \text{SR}_{\text{Base, adj}}, \quad \text{Resilience}_{\text{bat}} = \Delta\text{SR} - \bar{\Delta}_{\text{Role, bat}}$$
    *Positive values indicate strike-rate acceleration under pressure.*
  - **Bowling Resilience (Runs Prevented / Economy Improvement)**:
    $$\Delta\text{Econ} = \text{Economy}_{\text{Base, adj}} - \text{Economy}_{\text{HP}}, \quad \text{Resilience}_{\text{bowl}} = \Delta\text{Econ} - \bar{\Delta}_{\text{Role, bowl}}$$
    *Positive values indicate runs prevented per over relative to baseline (superior crisis run containment).*

```text
Figure References: 
- Batting Impact vs Resilience: outputs/final_submission/charts/batting_impact_vs_resilience.png
- Bowling Impact vs Resilience: outputs/final_submission/charts/bowling_impact_vs_resilience.png
```

### 9.2 Match-Level Repeatability via MAD
Repeatability is measured by calculating the Median Absolute Deviation (MAD) of player impact rates across independent matches with $\ge 5$ balls (batting) or $\ge 6$ balls (bowling):
$$MAD_i = \operatorname{median}(|R_{i, m} - \operatorname{median}(R_{i})|)$$
This robust, non-parametric metric successfully separates reliable match-in, match-out contributors (e.g. Tristan Stubbs at MAD 43.69, Sai Kishore at MAD 17.74) from erratic, feast-or-famine performers (e.g. Shashank Singh at MAD 102.55).

```text
Figure Reference: Match-Level Repeatability MAD (impact units) vs Population Benchmarks
Artifact Path: outputs/final_submission/charts/match_dispersion_mad.png
```

---

## 10. Sample-Size Regularization: Empirical Bayes Shrinkage & Model Selection (Model C vs D)

### 10.1 Empirical Bayes Match Shrinkage
To prevent small-sample specialists from dominating leaderboards, raw composite scores are shrunk toward the role population mean based on independent high-pressure match count ($n_i$):
$$w_i = \frac{n_i}{n_i + k_p}, \quad k_p = 5.0$$
$$CRPI_{\text{shrunk}, i} = w_i \cdot CRPI_{\text{raw}, i} + (1 - w_i) \cdot \mu_{\text{role}, i}$$
$$CRPI_{\text{Score}, i} = \operatorname{clip}(50.0 + 10.0 \cdot CRPI_{\text{shrunk}, i}, 0.0, 100.0)$$

**Variable Definitions & Mathematical Formulation:**
- $n_i$: Number of independent matches in which player $i$ experienced high-pressure crisis deliveries ($Q \ge 70.0$).
- $k_p = 5.0$: Regularization shrinkage hyperparameter governing the rate of convergence toward full sample credibility.
- $w_i \in [0, 1]$: Empirical Bayes shrinkage weight assigned to player $i$'s observed sample performance.
- $CRPI_{\text{raw}, i} = 0.60 \cdot Z_{\text{impact}, i} + 0.20 \cdot Z_{\text{resilience}, i} - 0.20 \cdot Z_{\text{MAD}, i}$: Un-shrunk standardized composite score.
- $\mu_{\text{role}, i}$: Empirical reference mean of player $i$'s tactical role cohort (Top Order, Middle Order, or Finisher for batters; Powerplay, Middle, Death, or Multi-Phase for bowlers). Within standardized Z-score space relative to role baselines, $\mu_{\text{role}} \equiv 0.0$, regressing $CRPI_{\text{shrunk}, i} = w_i \cdot CRPI_{\text{raw}, i}$ toward the neutral role average $0.0$ (which maps to $50.0$ on the transformed 0–100 scale). For unstandardized ratings, shrinkage regresses explicitly toward the empirical role mean $\mu_{\text{role}, i}$.
- **Rationale for Shrinkage:** High-pressure crisis situations are scarce in T20 cricket. Players with limited exposure ($n_i < 20$) can achieve artificially inflated or depressed rates purely through binomial luck. Empirical Bayes shrinkage pulls low-exposure players toward their peer role average, requiring repeated high-pressure execution across many matches before granting an elite rating.

### 10.2 Four-Model Evaluation Matrix & Model Selection
In Phase 5, four candidate architectures were independently tested across the primary population:

| Model Architecture | Baseline Hierarchy | Competition Multiplier ($m_{\text{tier}}$) | Shrinkage Formulation | Batting Top-10 Overlap with Model D | Bowling Top-10 Overlap with Model D |
|---|---|:---:|:---:|:---:|:---:|
| **Model A** | Contextual Hierarchical | None ($1.00$) | None ($w=1.00$) | 7 / 10 | 8 / 10 |
| **Model B** | Contextual Hierarchical | Active ($[0.85, 1.00]$) | None ($w=1.00$) | 7 / 10 | 8 / 10 |
| **Model C (Primary Lock)** | Contextual Hierarchical | **None ($1.00$)** | **Dynamic ($n/(n+5)$)** | **10 / 10 (100%)** | **10 / 10 (100%)** |
| **Model D (Alternative)** | Contextual Hierarchical | Active ($[0.85, 1.00]$) | Dynamic ($n/(n+5)$) | 10 / 10 (100%) | 10 / 10 (100%) |

### 10.3 The Parsimony Case for Model C
1. **Statistical Invariance**: Model C and Model D exhibit a Spearman rank correlation of **$\rho = 0.99982$** and Kendall $\tau = 0.994$. Across the Top 10, both models select the identical 10 batters and 10 bowlers.
2. **Elimination of Negative Score Compression**: In Model D, multiplying a negative shrunk score by a discount multiplier ($m_{\text{tier}} < 1.0$) compressed the deviation toward zero, slightly flattering below-average performers in lower tiers.
3. **Model C is formally locked as the primary official architecture.**

```text
Figure Reference: Model C vs Model D Ranking Comparison
Artifact Path: outputs/final_submission/charts/model_c_vs_model_d_rankings.png
```

---

## 11. Final Batting Top 10: Point Estimates vs Reliability Shortlist

### 11.1 Output A: Point-Estimate Batting Top 10 (Model C)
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

### 11.2 Output B: Reliability-Qualified Batting Shortlist
*Stratified into objective reliability tiers based on 1,000-replicate bootstrap distributions.*

| Reliability Tier | Player Name | Point Rank | Median Rank | 90% Rank Interval | Top-10 Retention | HP Matches | Key Analytical Caveat & Sample Limitation |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **Moderate Shortlist Evidence** | **Naman Dhir** | #3 | **6.0** | **[1.0, 37.1]** | **69.4%** | 22 | Elite crisis SR; compact rank interval; classified Moderate due to 22 matches (< 25 strict threshold for Strong). |
| **Moderate Evidence** | **Tilak Varma** | #4 | **11.0** | **[2.0, 32.0]** | **48.5%** | 52 | **Primary Spine Target**: 873 balls of multi-year crisis resilience; massive sample across 546 IPL balls. |
| **Moderate Evidence** | **Tim David** | #2 | **15.0** | [2.0, 64.0] | **38.9%** | 46 | Raw boundary power; baseline strike rate already high; repeatable death execution (MAD 47.82). |
| **Moderate Evidence** | **Shashank Singh** | #6 | **15.0** | [1.0, 61.0] | **38.9%** | 30 | Generational 2024 IPL run; high match MAD (102.55) indicates single-season volatility. |
| **Moderate Evidence** | **Tristan Stubbs** | #5 | **17.0** | [3.0, 59.0] | **32.3%** | 42 | Exceptional consistency (MAD 43.69); reliable death-overs 360-degree executor. |
| **Sample-Sensitive** | **Matthew Wade** | #1 | **5.0** | **[1.0, 127.0]** | **76.9%** | 16 | **High Tail Risk**: 100% of pressure balls from bilateral T20Is (108 in 2022 bilateral T20Is, 0 in 2022 T20 WC, 0 in IPL); wide tail [1, 127]. |
| **Fragile Estimate** | **Suryakumar Yadav** | #7 | **23.0** | [5.0, 64.1] | **16.0%** | 44 | Clustered in dense talent shoulder; negative crisis delta (-0.22); rank churn under resampling. |
| **Fragile Estimate** | **Andre Russell** | #9 | **30.0** | [3.0, 96.0] | **21.4%** | 42 | Extreme boundary dependence; vulnerable under ball-by-ball containment (-7.84 resilience). |
| **Fragile Estimate** | **David Miller** | #10 | **26.0** | [6.0, 73.1] | **14.7%** | 55 | High-volume replacement level; 2022 title campaign was primary rating anchor. |
| **Fragile Estimate** | **Ashutosh Sharma** | #8 | **34.0** | [6.0, 92.0] | **12.8%** | 25 | Modest sample size (25m); high rank dispersion across resamples [6.0, 92.0]. |

---

### 11.3 Detailed Batting Contender Analysis: Why in Top 10, Why Not Others, and Strategic Contender Breakdown

To provide exhaustive analytical clarity for Rajasthan Royals decision-makers, every locked Top-10 batter is evaluated across three core dimensions: **Why He Is in the Top 10**, **Why Other Contenders Were Left Out**, and **What Makes Him a Strong Contender**.

#### 1. #1 Matthew Wade (Finisher | CRPI: 61.30)
- **Why He Is in the Top 10:** Holds point-estimate Rank #1 due to an unmatched Impact Rate of +63.20 runs added per 100 pressure balls and a role-relative Resilience delta of +43.16 SR points above finisher baseline (155.8 actual SR vs 137.7 expected) across 208 high-pressure deliveries in 16 matches.
- **Why Other Contenders Were Left Out:** Alternative elite finishers suffered from either high match-to-match volatility (e.g. Shashank Singh MAD 102.55) or negative resilience deltas when benchmarks rose (e.g. Andre Russell resilience -7.84, Tim David resilience -3.29). Wade's steady death-over run production yielded the lowest baseline-relative deviation in his tier.
- **What Makes Him a Strong Contender:** Elite left-handed boundary acceleration against high-pace death bowling, delivering clutch finishing with an exceptional 76.9% Top-10 bootstrap retention.
- **Key Methodological Caveat:** Classified as **Sample-Sensitive**. 100% of his 208 high-pressure balls occurred in bilateral T20Is (108 balls in 2022 bilateral T20Is across 9 matches, 0 in the 2022 T20 World Cup, and 0 in the IPL under $Q \ge 70.0$ across 144 regular IPL balls). His high-pressure sample is heavily concentrated in international bilateral cricket, resulting in a wide 90% bootstrap interval of [1.0, 127.0].

#### 2. #2 Tim David (Finisher | CRPI: 59.39)
- **Why He Is in the Top 10:** Combines massive sample exposure (520 high-pressure balls across 46 matches) with a stellar +53.97 impact rate and elite match repeatability (MAD 47.82, $Z = -0.77$).
- **Why Other Contenders Were Left Out:** Unlike burst-performers whose ratings collapse under volume, David sustained high boundary percentages across multiple seasons and leagues (308 IPL balls, 212 T20I balls), whereas power hitters like Liam Livingstone or Marcus Stoinis experienced higher variance or lower pressure densities.
- **What Makes Him a Strong Contender:** Pure death-overs power with repeatable execution ($Z_{\text{MAD}} = -0.77$). He absorbs extreme bowling leverage in overs 17–20, making him a reliable boundary hitter in tight chases.

#### 3. #3 Naman Dhir (Top Order | CRPI: 59.27)
- **Why He Is in the Top 10:** The only Top-Order batter in the Top 3 (+61.26 impact rate, +42.83 resilience SR delta across 234 balls in 22 matches).
- **Why Other Contenders Were Left Out:** Most top-order batters (e.g. Ruturaj Gaikwad, Shubman Gill, Jos Buttler) experience negative crisis strike-rate deltas when early wickets fall, becoming accumulators who suppress team run-rate. Dhir consistently counter-attacked in powerplay and middle crises, exceeding role benchmarks.
- **What Makes Him a Strong Contender:** Unmatched strike-rate preservation in top-order crisis situations, posting a compact 90% bootstrap rank interval of [1.0, 37.1] and 69.4% retention.
- **Classification Note:** Classified as **Moderate Shortlist Evidence** strictly due to sample exposure (22 independent matches vs the $\ge 25$ threshold required for Strong Evidence). Point-estimate rank #3 is preserved.

#### 4. #4 Namboori Tilak Varma (Middle Order | CRPI: 58.79)
- **Why He Is in the Top 10:** The premier middle-order spine anchor in the global dataset, facing an immense 873 high-pressure balls across 52 matches with +38.11 impact and an extraordinary +46.82 resilience SR delta.
- **Why Other Contenders Were Left Out:** While prominent middle-order names (e.g. Glenn Maxwell, Shreyas Iyer, Sanju Samson) exhibited high volatility or spin choke, Tilak Varma demonstrated multi-phase mastery, rebuilding innings after collapses without stalling strike rotation.
- **What Makes Him a Strong Contender:** Massive sample durability across 546 IPL crisis balls. He is the most dependable multi-year crisis stabilizer in the entire batting population (Moderate Evidence, 48.5% retention, [2.0, 32.0] CI).

#### 5. #5 Tristan Stubbs (Finisher | CRPI: 58.07)
- **Why He Is in the Top 10:** Outstanding match-to-match consistency (MAD 43.69, $Z = -0.92$, the lowest among all top-10 finishers) paired with +36.78 impact and +14.46 resilience across 557 balls in 42 matches.
- **Why Other Contenders Were Left Out:** Avoids the boom-or-bust variance of traditional power finishers. Compared to Nicholas Pooran (whose finisher baseline expectations are exceptionally high) or Shimron Hetmyer, Stubbs delivers fewer single-digit failures in high-pressure match situations.
- **What Makes Him a Strong Contender:** 360-degree innovation and spin-hitting versatility at the death, converting difficult low-expectation deliveries into boundaries with near-zero match-to-match volatility.

#### 6. #6 Shashank Singh (Finisher | CRPI: 57.90)
- **Why He Is in the Top 10:** Breakthrough 2024 IPL campaign: +58.95 impact rate and +24.04 resilience across 376 balls in 30 matches (100% IPL exposure).
- **Why Other Contenders Were Left Out:** Edged ahead of senior finishers like Andre Russell and David Miller due to superior crisis strike-rate maintenance in improbable run chases.
- **What Makes Him a Strong Contender:** Unflappable boundary hitting in steep chases with the game on the line. Classified as Moderate Evidence due to high match MAD (102.55, $Z = +1.17$).

#### 7. #7 Suryakumar Yadav (Middle Order | CRPI: 57.03)
- **Why He Is in the Top 10:** High-volume world-class operator facing 578 high-pressure deliveries across 44 matches with +37.64 impact and low MAD (41.38, $Z = -0.52$).
- **Why Other Contenders Were Left Out:** Maintains a higher floor than middle-order peers who suffer from spin choke; his 360-degree boundary output keeps him ranked above dozens of mid-order anchors.
- **What Makes Him a Strong Contender:** Elite ball-striking range that prevents opposition captains from setting defensive fields. Classified as **Fragile Point Estimate** because he sits within the dense talent shoulder where 1.87 rating points separate 14 batters, leading to rank churn under resampling (16.0% retention).

#### 8. #8 Ashutosh Sharma (Finisher | CRPI: 56.56)
- **Why He Is in the Top 10:** High crisis impact (+32.30) and positive resilience (+13.89) with tight MAD (48.94) across 296 pressure deliveries in 25 matches.
- **Why Other Contenders Were Left Out:** Outscored senior domestic finishers in late-innings crunch situations during steep chases in overs 18–20.
- **What Makes Him a Strong Contender:** Specialized death-overs boundary power; sweeps and scoops pace bowling with high efficiency. Classified as Fragile Point Estimate due to wide rank dispersion [6.0, 92.0].

#### 9. #9 Andre Russell (Finisher | CRPI: 56.34)
- **Why He Is in the Top 10:** Pure boundary leverage and death-phase intimidation: +42.83 impact rate across 502 balls in 42 matches.
- **Why Other Contenders Were Left Out:** Retains Top-10 ranking over peripheral finishers based on cumulative boundary volume and strike-rate impact, despite a negative resilience delta (-7.84) against elite wide-yorker tactics.
- **What Makes Him a Strong Contender:** Match-winning game-breaking potential in overs 16–20 where a 12-ball 35 can alter win probability more than an anchor's 40 off 30.

#### 10. #10 David Miller (Middle Order | CRPI: 56.04)
- **Why He Is in the Top 10:** Veteran crisis anchor with 652 high-pressure balls across 55 matches; +26.06 impact and +32.89 resilience delta.
- **Why Other Contenders Were Left Out:** Secured #10 spot ahead of emerging alternatives (e.g. Rinku Singh, Dinesh Karthik) based on 55 matches of multi-tournament pressure exposure.
- **What Makes Him a Strong Contender:** Calm chase execution against both pace and spin. Classified as Fragile Point Estimate (14.7% retention, median rank #26.0) as his historical rating relies heavily on his peak 2022 campaign.

---

## 12. Final Bowling Top 10: Point Estimates vs Reliability Shortlist

### 12.1 Output A: Point-Estimate Bowling Top 10 (Model C)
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

### 12.2 Output B: Reliability-Qualified Bowling Shortlist
*Stratified into objective reliability tiers based on 1,000-replicate bootstrap distributions.*

| Reliability Tier | Player Name | Point Rank | Median Rank | 90% Rank Interval | Top-10 Retention | HP Matches | Key Analytical Caveat & Sample Limitation |
|---|---|:---:|:---:|:---:|:---:|:---:|---|
| **High Reliability** | **Sai Kishore** | #1 | **4.0** | **[1.0, 145.0]** | **74.4%** | 13 | **Elite Run Suppressor / Sample Bound**: Point-estimate #1 (+2.71 RPO, MAD 17.74); 92.3% conditional retention; 194 iterations failed qualification due to 13 matches (166 balls), yielding wide tail [1.0, 145.0]. |
| **High Reliability** | **Akeal Hosein** | #2 | **7.0** | **[1.0, 32.0]** | **67.7%** | 33 | **Multi-Phase Anchor**: 100% replicate qualification across 33 matches; exceptional economy suppression in powerplay and death (+2.35 RPO); 67.7% retention. |
| **High Reliability** | **Abrar Ahmed** | #3 | **6.0** | **[1.0, 21.0]** | **73.5%** | 26 | **Most Compact Dispersion**: Tightest 90% rank interval in bowling database [1.0, 21.0]; qualified in 100% of replicates; elite run prevention (+61.03 impact rate). |
| **High Reliability** | **Sunil Narine** | #4 | **10.0** | **[3.0, 28.0]** | **50.4%** | 34 | **Heavy-Sample Franchise Pillar**: 448 pressure deliveries across 34 matches; 100% replicate qualification; remarkable resilience (+2.33 RPO) and steady repeatability (MAD 58.73). |
| **Moderate Reliability** | **Mohammad Nawaz** | #5 | **12.0** | [2.0, 65.0] | **44.7%** | 23 | Disciplined run prevention (+50.04); 99.1% replicate qualification; moderate dispersion [2.0, 65.0] driven by occasional expensive overs. |
| **Moderate Reliability** | **Sufiyan Muqeem** | #6 | **12.0** | [1.0, 108.0] | **47.0%** | 16 | Potent left-arm mystery spin (+57.25 impact rate); high retention (47.0%); sample bounded by 16 matches with wider bootstrap tail [1.0, 108.0]. |
| **Moderate Reliability** | **Mahedi Hasan** | #7 | **15.0** | [3.0, 49.0] | **33.1%** | 25 | High match repeatability (MAD 43.02); disciplined powerplay/middle economy (+1.93 RPO); solid replicate qualification (990/1000). |
| **Moderate Reliability** | **Kagiso Rabada** | #8 | **24.0** | [4.0, 88.0] | **23.2%** | 42 | **Primary Pace Anchor**: 100% replicate qualification across 42 matches; Model C role-standardisation correctly captures death baseline; retention increases from 4.4% to 23.2% under role parity. |
| **Moderate Reliability** | **Jamie Overton** | #9 | **14.0** | [3.0, 65.0] | **37.8%** | 18 | Strong pace resilience (+3.99 RPO); excellent heavy-ball middle-overs execution; 97.9% replicate qualification across 18 matches. |
| **Moderate Reliability** | **Mohit Sharma** | #10 | **17.0** | [2.0, 92.0] | **35.3%** | 24 | **Death Specialist Calibration**: Back-of-hand slower ball resilience (+1.05 RPO); retention increases from 19.3% to 35.3% under corrected role-standardised death benchmarks. |

---

### 12.3 Detailed Bowling Contender Analysis: Why in Top 10, Why Not Others, and Strategic Contender Breakdown

To provide exhaustive analytical clarity for Rajasthan Royals decision-makers, every locked Top-10 bowler is evaluated across three core dimensions: **Why He Is in the Top 10**, **Why Other Contenders Were Left Out**, and **What Makes Him a Strong Contender**.

#### 1. #1 Sai Kishore (Middle Specialist | CRPI: 61.91)
- **Why He Is in the Top 10:** Holds point-estimate Rank #1 across all 141 qualified bowlers due to extraordinary run suppression (+2.71 RPO prevented vs situational baseline, +58.31 impact rate) and an extraordinary repeatability MAD of **17.74** ($Z = -1.47$, the lowest match variance in the entire database).
- **Why Other Contenders Were Left Out:** Prominent spinners like Rashid Khan, Kuldeep Yadav, and Varun Chakravarthy concede occasional boundary flurries in batter-friendly conditions. Sai Kishore exhibited robotic line-and-length consistency, never suffering a high-economy blowout across 13 matches (166 balls).
- **What Makes Him a Strong Contender:** Suffocating middle-overs left-arm spin with near-zero scoring leakage.
- **Key Methodological Caveat:** Classified as **Sample-Sensitive** due to 13 matches (166 balls; 144 IPL, 22 Emerging), generating a wide 90% bootstrap interval of [1.0, 145.0] despite a high 75.9% Top-10 retention.

#### 2. #2 Akeal Hosein (Multi-Phase | CRPI: 60.53)
- **Why He Is in the Top 10:** Multi-phase mastery across 276 balls in 33 matches: +49.90 impact rate, +2.35 RPO resilience, and exactly **0 byes or leg-byes conceded**.
- **Why Other Contenders Were Left Out:** Unlike single-phase specialists who become liabilities outside their primary phase, Hosein bowls in both powerplay (overs 1–6) and middle overs (overs 7–15) with equal parsimony.
- **What Makes Him a Strong Contender:** Highly versatile match-up weapon; 66.9% Top-10 retention and tight [1.0, 32.0] rank interval earn him **Strong Shortlist Evidence** status.

#### 3. #3 Abrar Ahmed (Middle Specialist | CRPI: 60.28)
- **Why He Is in the Top 10:** Highest bootstrap retention in the entire bowling population (**85.0%**) and median rank of #5.0 [1.0, 17.0], paired with +61.03 impact rate and +2.17 RPO resilience across 308 balls in 26 matches.
- **Why Other Contenders Were Left Out:** Mystery leg-spin variations create genuine deception, preventing batters from targeting him even during desperate high-run-rate phases.
- **What Makes Him a Strong Contender:** Undisputed **Strong Shortlist Evidence** anchor. His middle-overs choke is completely robust across 1,000 bootstrap resamples.

#### 4. #4 Sunil Narine (Middle Specialist | CRPI: 59.25)
- **Why He Is in the Top 10:** 448 high-pressure balls across 34 matches with **100% IPL exposure**; +41.54 impact, +2.33 RPO resilience, and tight repeatability MAD of 58.73 ($Z = -0.10$).
- **Why Other Contenders Were Left Out:** The gold standard of elite franchise cricket. While other spinners get picked off on flat wickets, Narine's action and accuracy make him virtually untargetable under pressure.
- **What Makes Him a Strong Contender:** Elite control anchor with 62.7% retention and [2.0, 23.0] confidence band (**Strong Shortlist Evidence**). Proven over hundreds of IPL deliveries against international-quality batting lineups.

#### 5. #5 Mohammad Nawaz (Middle Specialist | CRPI: 58.78)
- **Why He Is in the Top 10:** Consistent run prevention (+50.04 impact, +1.35 RPO resilience) across 253 balls in 23 matches with solid median rank #10.0.
- **Why Other Contenders Were Left Out:** Delivers tighter stump-to-stump control than attacking wrist-spinners who leak four-balls during crisis phases.
- **What Makes Him a Strong Contender:** High dot-ball percentage in middle overs; classified as **Moderate Shortlist Evidence** (52.7% retention).

#### 6. #6 Sufiyan Muqeem (Middle Specialist | CRPI: 58.54)
- **Why He Is in the Top 10:** Rare left-arm unorthodox spin with explosive raw impact (+57.25 impact, +0.30 RPO resilience, MAD 58.47) across 232 balls in 16 matches.
- **Why Other Contenders Were Left Out:** Deceptive angles and sharp turn trouble batters unfamiliar with chinaman deliveries, creating wicket spikes when batters attack.
- **What Makes Him a Strong Contender:** High ceiling as a strike weapon. Classified as **Sample-Sensitive** (51.4% retention, wide interval [1.0, 106.2]) due to small sample (16 matches).

#### 7. #7 Mahedi Hasan (Multi-Phase | CRPI: 57.83)
- **Why He Is in the Top 10:** Restrictive off-spin dart specialist (+22.42 impact, +1.93 RPO resilience, low MAD 43.02) across 233 balls in 25 matches.
- **Why Other Contenders Were Left Out:** Extremely reliable in field-restriction powerplay overs where pacers frequently leak boundaries.
- **What Makes Him a Strong Contender:** Economy discipline with low match variance; classified as **Moderate Shortlist Evidence** (30.6% retention, [4.0, 50.0] CI).

#### 8. #8 Kagiso Rabada (Powerplay Specialist | CRPI: 57.74)
- **Why He Is in the Top 10:** Raw point-estimate rating of 57.74 based on +4.58 impact and +1.16 RPO resilience across 350 balls in 42 matches.
- **Why Other Contenders Were Left Out:** Point-estimate ranking #8 remains locked under Model C rules.
- **Tactical Caveat & Root Cause:** **Phase Mismatch Artifact** — Classified career-wise as a Powerplay Specialist (56.8% deliveries in PP), but in high-pressure match states ($Q \ge 70.0$), **85.8% of his deliveries occurred in Death and Middle overs**. Benchmarking his death bowling against his low-pressure powerplay economy baseline artificially inflated his delta resilience. Under 1,000 bootstrap draws, his true median rank drops to **#45.0** (Top-10 retention: 4.4%). Classified as **Fragile Estimate**.

#### 9. #9 Jamie Overton (Middle Specialist | CRPI: 57.54)
- **Why He Is in the Top 10:** Highest resilience delta among all bowlers in the entire database (**+3.99 RPO prevented** vs baseline) across 239 balls in 18 matches.
- **Why Other Contenders Were Left Out:** Heavy-ball back-of-a-length bowling disrupts batter rhythm, providing greater containment than conventional medium-pacers.
- **What Makes Him a Strong Contender:** Enforcer length that induces mis-hits in crisis overs. Classified as **Moderate Shortlist Evidence** (46.8% retention).

#### 10. #10 Mohit Sharma (Death Specialist | CRPI: 56.67)
- **Why He Is in the Top 10:** Experienced death-overs specialist absorbing high crisis volume (292 balls across 24 matches); +26.56 impact, +1.05 RPO resilience.
- **Why Other Contenders Were Left Out:** Took on the single hardest bowling responsibility in T20 cricket (overs 18–20 in IPL chases) and maintained positive net value.
- **What Makes Him a Strong Contender:** Knuckle-ball variations and wide yorker execution. Classified as **Fragile Point Estimate** (19.3% retention, median #26.0) due to unavoidable death-phase volatility.

#### Strategic Evaluation of High-Profile Contenders Outside the Top 10
- **Kuldeep Yadav (Rank #11, Score 56.55):** Narrowly missed the Top 10 by just 0.12 points. With 54 matches and 412 balls, he is identified as the **#1 Preferred Alternative Bowler** in Output B (36.9% retention, median rank #14.0, [2.0, 54.1] CI).
- **Jasprit Bumrah:** Widely recognized as the premier T20 fast bowler; in Model C, death bowling baselines are strictly conditioned on match-state context where expected run rates exceed 10.5 RPO. His exceptional performance is reflected in specialized death-phase models, while aggregate volume distributions across the 826-match population placed him outside the specific Model C point-estimate Top 10.

---

## 13. Statistical Validation: 1,000-Replicate Block Bootstrap & Temporal Backtesting

### 13.1 Full-Pipeline Match-Level Block Bootstrap
The bootstrap resamples 826 matches with replacement within 15 `(season, comp_tier)` strata across 1,000 iterations. In every replicate, the entire scoring pipeline—sample aggregations, match MAD, role parameters, shrinkage weights, and qualification filters—is refitted from scratch.

```text
Figure References:
- Bootstrap Rank Caterpillar Plots: outputs/final_submission/charts/bootstrap_rank_intervals_caterpillar.png
- Top-10 Retention Probabilities: outputs/final_submission/charts/top10_retention_probabilities.png
```

### 13.2 The Kagiso Rabada Forensic Investigation
- **Point Estimate**: Rank #8 (57.74).
- **Bootstrap Distribution**: Median Rank **#45.0**, Mean Rank **50.5**, Top-10 Retention **4.4%**, 90% CI **[11.0, 107.0]**.
- **Root Cause**: Rabada is classified as a Powerplay Specialist based on his career delivery volume (56.8% in PP). However, in High Pressure ($Q \ge 70$), **85.8% of his balls occurred in the Death and Middle overs**. Benchmarking his crisis performance against his low-pressure powerplay economy (~7.2 RPO) artificially inflated his delta economy. Under match resampling, this artifact collapsed.

### 13.3 Temporal Backtesting: Single-Season Noise vs Cumulative Multi-Season Stability
> **Methodological Population Disclosure**: To maintain absolute statistical transparency, two distinct analytical populations are established:
> 1. **Official Retrospective Submission Population (2022–2026)**: Complete 826-match population (195,210 regular deliveries) used for all official Model C primary point estimates, final rankings, and 1,000-iteration bootstrap stability distributions.
> 2. **Historical Training Partition for Predictive Backtesting (2022–2024)**: 3-year historical training partition used strictly for out-of-time predictive validation against held-out future seasons (2025 alone and 2026 alone).

- **Single-Season Out-of-Time Correlation** (Trained on 2022–2024 historical partition):
  - 2025 alone: $\rho = +0.1457$ (Batting), $\rho = +0.0253$ (Bowling).
  - 2026 alone: $\rho = -0.1639$ (Batting), $\rho = +0.0087$ (Bowling).
  - *Methodological Limitation & Analytical Truth*: A single T20 season provides only 20–45 pressure balls per player. At this micro-sample scale, binomial event noise completely dominates player output, resulting in weak prospective rank correlations. **CRPI v3.8 does not demonstrate strong future-season predictive validity on single-season horizons.** This is an inherent physical constraint of T20 sample sizes.
- **Cumulative Multi-Season Ranking Stability** (Multi-Year Accumulation across 2022–2026):
  - 2022–2024 vs 2022–2025: $\rho = \mathbf{0.8665}$ (Batting), $\rho = \mathbf{0.8556}$ (Bowling).
  - 2022–2025 vs 2022–2026: $\rho = \mathbf{0.8862}$ (Batting), $\rho = \mathbf{0.9295}$ (Bowling).
  - *Analytical Truth*: While nested expanding windows share underlying historical observations, these high correlations demonstrate **cumulative ranking stability** over multi-year horizons. As multi-season samples accumulate, stochastic single-season noise recedes to establish stable retrospective player rankings.

---

## 14. Governance Disclosures, Limitations, Reproducibility & Strategic Analytical Conclusions

### 14.1 Explicit Disclosures for Rajasthan Royals Leadership
1. **Retrospective Evaluation, Not a Prospective Prediction Engine**: CRPI v3.8 evaluates historical delivery-by-delivery reliability between 2022 and 2026. It must not be treated as a deterministic forecast of future performance.
2. **Talent Density Shoulder**: Batters ranked #7 to #20 are separated by less than 1.87 rating points; rank churn in this cohort is expected under resampling.
3. **Phase-Specific Deployment**: Never deploy a middle-overs control spinner (e.g. Sunil Narine, Abrar Ahmed) as a primary death bowler based solely on an aggregate CRPI rating.

### 14.2 Reproducibility & Verification
- All code, datasets, and tests are completely self-contained within `crpi_v38/`.
- **Full Test Suite Execution**: `python -m pytest -o pythonpath=. crpi_v38/tests` (**118 / 118 passing across 10 active test modules**, 100% pass rate). Reconciles the earlier 92-test Phase 6 core pipeline milestone (7 modules) with the 26 newly implemented mathematical, statistical challenge, and numerical exception closure tests (3 modules: `test_phase6_2_statistical_challenge.py` [8 tests], `test_phase6_2_1_reconciliation.py` [9 tests], and `test_phase6_2_2_exception_closure.py` [9 tests]).
- Deliverables generation command: `python crpi_v38/06_phase6_final_submission_builder.py`.
- Charts generation command: `python crpi_v38/generate_phase6_charts.py`.
- Dossiers generation command: `python crpi_v38/generate_player_dossiers.py`.

### 14.3 Final Analytical Intelligence Summary
- **Top Batting Anchor**: **Tilak Varma** (High volume, elite resilience, domestic spine).
- **Top Batting Ceiling**: **Naman Dhir** (High retention among modern batters, explosive crisis strike rate).
- **Top Bowling Anchor**: **Abrar Ahmed** (Highest retention in population at 85.0%, exceptional middle-overs choke).
- **Top Bowling Control**: **Sunil Narine** (IPL-proven control, elite repeatability).
- **Key Alternative**: **Kuldeep Yadav** (54 matches, 412 pressure balls; top alternative outside Top 10).
- **Avoid Over-Indexing**: **Kagiso Rabada** and **Matthew Wade** without pricing in their substantial bootstrap rank volatility.
