# CRPI v3.8 — Implementation Phase 4 Pre-Implementation Scoring Audit
## Comprehensive Forensic Code Audit, Methodology Mapping & Denominator Specification

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Document ID:** CRPI-P4-AUD-01  
**Author:** Senior Cricket Data Scientist, Quantitative Model Engineer & Statistical Auditor  
**Date:** November 18, 2026  
**Governing Documents:**
- `CRPI v3.8 — Final Master Plan` (Foundational Charter)
- `CRPI_V3_8_METHODOLOGY_GOVERNANCE_ADDENDUM.md`
- `METHODOLOGY_DECISION_REGISTER.md` (DEC-01 through DEC-11)
- `EXPECTED_PERFORMANCE_SPECIFICATION.md`
- `RESILIENCE_BASELINE_SPECIFICATION.md`
- `CROSS_COMPETITION_CALIBRATION_DESIGN.md`
- `PHASE_3_3_IMPLEMENTATION_REPORT.md`

**Status:** **AUDIT COMPLETE — PREPARED PRIOR TO CODE MODIFICATION**

---

### 1. Executive Summary & Audit Purpose

Following the formal authorization of Implementation Phase 4 by the project owner, this document establishes the pre-implementation technical audit of the CRPI v3.8 scoring engine (`crpi_v38/src/crpi_scoring.py` and `crpi_v38/03_crpi_calculator.py`).

In accordance with strict model governance protocols, no scoring code modifications are performed until:
1. Every confirmed defect (DEF-03, DEF-05, DEF-06, DEF-07, DEF-13) is mapped to exact line numbers in the existing codebase, governing mathematical equations, and acceptance tests.
2. A mandatory bowling denominator audit is conducted to ensure that the Phase 3.3 neutral treatment of non-bowler extras (Model B) does not create artificial dilution or inflation in bowling-impact aggregation.
3. The exact mathematical aggregation and standardisation formulas are locked.

---

### 2. Mandatory Denominator Audit: Bowling Run Prevention & Model B Neutral Treatment

#### 2.1 The Four-Way Delivery & Exposure Taxonomy
To eliminate ambiguity between cricket match state, player figures, and statistical impact metrics, every delivery must be classified into one of four distinct categories:

| Taxonomy Category | Definition & Criteria in Dataset | Match-State Effect | Official Bowler Figures | Direct Bowling Run Impact |
|---|---|---|---|---|
| **1. Legal Ball for Match State ($N_{\text{legal}}$)** | `is_legal == True` (`extras_type` not wide, not Overstep, not other) | Increments over ball count; advances match state; subject to par/chase dynamics | Counts as legal ball bowled in bowler's overs | Variable (depends on delivery outcome) |
| **2. Direct Bowling-Impact Opportunity ($N_{\text{impact}}$)** | `is_legal == True` AND `extras_type` not in `['byes', 'legbyes', 'Penalty']` | Increments over ball count; batsman plays/misses; bowler directly responsible for runs scored off bat/conceded | Counts as legal ball bowled; runs charged to bowler | **Active direct run impact**: $\mathbb{E}[\text{bowler\_runs}] - \text{bowler\_chargeable\_runs}$ |
| **3. Bowler-Chargeable Runs ($R_{\text{bowler}}$)** | `bowler_runs_conceded` (runs off bat on legal balls; bat runs + 1 on no-balls; extras on wides) | Total runs added to batting team total on delivery | Directly debited against bowler's analysis and economy | Conceding runs debits the bowler's prevented value |
| **4. Non-Bowler Extras ($R_{\text{non\_bowler}}$)** | `extras_type.isin(['byes', 'legbyes', 'Penalty'])` | Advances team score and legal balls; batsman misses or strikes pad | Charged to team extras; **zero** runs charged to bowler | **Zero direct run impact**: $\text{prevented\_runs} \equiv 0.00$ under Model B |

#### 2.2 Mathematical Analysis of the Bowling Denominator
In Phase 3.3, Model B was implemented for byes and leg-byes:
$$\text{bowling\_prevented\_runs} = \begin{cases} 
0.00 & \text{if } \text{extras\_type} \in \{\text{'byes'}, \text{'legbyes'}, \text{'Penalty'}\} \\
\mathbb{E}[\text{bowler\_runs}] - \text{bowler\_chargeable\_runs} & \text{if other legal delivery} \\
0.00 - \text{bowler\_chargeable\_runs} & \text{if illegal delivery (wide, no-ball)}
\end{cases}$$

Consider a bowler evaluated across $N_{\text{legal}}$ balls, of which $N_{\text{byes}}$ are byes/leg-byes and $N_{\text{impact}} = N_{\text{legal}} - N_{\text{byes}}$ are direct impact deliveries:
1. **If Denominator = $N_{\text{legal}}$ (All Legal Balls):**
   $$\text{Rate}_{\text{legal}} = \frac{\sum_{i=1}^{N_{\text{impact}}} \text{prevented}_i + \sum_{j=1}^{N_{\text{byes}}} 0.00}{N_{\text{impact}} + N_{\text{byes}}} \times 100 = \left(\frac{N_{\text{impact}}}{N_{\text{legal}}}\right) \cdot \text{Rate}_{\text{direct}}$$
   - *Dilution Effect:* Because byes contribute $0.00$ to the numerator while adding $+1$ to the denominator, each bye scales down the bowler's rate by $\frac{N_{\text{impact}}}{N_{\text{legal}}}$.
   - For an elite bowler with positive prevented runs ($+25.0$ runs/100 balls), conceding byes past the keeper dilutes their positive rating toward zero.
   - For a struggling bowler with negative prevented runs ($-25.0$ runs/100 balls), conceding byes past the keeper dilutes their negative rating toward zero (artificially rewarding them).
2. **If Denominator = $N_{\text{impact}}$ (Direct Impact Deliveries):**
   $$\text{Rate}_{\text{direct}} = \frac{\sum_{i=1}^{N_{\text{impact}}} \text{prevented}_i}{N_{\text{impact}}} \times 100$$
   - Non-bowler extras have **strictly zero effect** on both numerator ($0.00$ credit) and denominator ($0$ impact opportunities).
   - Wicketkeeping errors (byes) neither reward, penalize, nor dilute the bowler's rating.

#### 2.3 Mathematical Formula Lock for Phase 4 Implementation:
To uphold full methodological defensibility:
- **Direct Bowling-Impact Rate:**
  $$\text{bowling\_impact\_rate}_i = \frac{\sum_{d \in \text{HP}} \text{bowling\_prevented\_runs}_{i, d}}{N_{\text{impact}, i}} \times 100$$
  where $N_{\text{impact}, i} = \sum_{d \in \text{HP}} \mathbf{1}_{\{\text{is\_legal} \ \land \ \text{extras\_type} \notin \{\text{'byes'}, \text{'legbyes'}, \text{'Penalty'}\}\}}$.
- **Qualification & Match Exposure:**
  $$\text{is\_qualified}_{\text{bowler}, i} = \mathbf{1}_{\{N_{\text{legal}, i} \ge 120 \ \land \ M_{\text{matches}, i} \ge 10\}}$$
  Legal balls ($N_{\text{legal}}$) remain the official cricket threshold for bowler qualification, ensuring compatibility with standard overs metrics.
- **Economy Rate Calculation (for Resilience):**
  $$\text{Econ}_i = \frac{\sum \text{bowler\_chargeable\_runs}_i}{N_{\text{legal}, i}} \times 6.0$$
  Preserves official ICC/IPL Law definitions where economy is runs conceded per legal overs bowled.

---

### 3. Detailed Forensic Defect Mapping

#### 3.1 DEF-03: Batting & Bowling Tier Multiplier Denominator Mismatch

- **Existing Code Location:**  
  `crpi_v38/src/crpi_scoring.py`:
  - Batting: lines 68 & 164
    ```python
    hp_agg = hp_b.groupby('striker_id').agg(
        ...
        tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).sum()),
    )
    ...
    batters['tier_multiplier'] = batters['tier_mult_sum'] / np.maximum(1, batters['hp_balls'])
    ```
  - Bowling: lines 220 & 308
    ```python
    hp_agg = hp_b.groupby('bowler_id').agg(
        ...
        tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).sum()),
    )
    ...
    bowlers['tier_multiplier'] = bowlers['tier_mult_sum'] / np.maximum(1, bowlers['hp_deliveries'])
    ```
- **Governing Methodology Equation:**  
  `CRPI v3.8 — Final Master Plan` (Section 9.3) & `CROSS_COMPETITION_CALIBRATION_DESIGN.md`:
  $$m_{\text{tier}, i} = \frac{\sum_{c \in \text{tiers}} n_{i, c} \cdot m_c}{\sum_{c \in \text{tiers}} n_{i, c}}$$
  where $m_c \in \{1.00 \text{ (IPL)}, 0.95 \text{ (T20I)}, 0.85 \text{ (Emerging)}\}$.
- **Nature of Defect:**  
  In batting, `hp_b` contains all deliveries where `striker_id.notna()`, which includes wides. `tier_mult_sum` summed tier multipliers over (balls faced + wides), while `hp_balls` in the denominator was balls faced (`extras_type != 'wide'`). This caused `tier_multiplier > 1.00` for batters on strike during wides (e.g. 110 mult sum / 100 balls = 1.10). In bowling, `tier_mult_sum` was divided by `hp_deliveries` (all rows) rather than legal balls bowled.
- **Required Implementation:**
  - For Batting: Restrict the summation to deliveries where `is_batter_ball_faced == True`:
    $$m_{\text{tier}, i}^{\text{bat}} = \frac{\sum_{d \in \text{HP Faced}} m(\text{comp\_tier}_d)}{N_{\text{faced}, i}}$$
  - For Bowling: Restrict the summation to deliveries where `is_legal == True` (or matching exposure):
    $$m_{\text{tier}, i}^{\text{bowl}} = \frac{\sum_{d \in \text{HP Legal}} m(\text{comp\_tier}_d)}{N_{\text{legal}, i}}$$
  - Enforce bounds: $0.85 \le m_{\text{tier}} \le 1.00$.
  - Keep multipliers configurable for Phase 5 comparisons (supporting $m_c \equiv 1.00$ under Models A and C).
- **Mathematical Consequence:**  
  Eliminates illegal bonus multipliers $> 1.00$. Guarantees that IPL-only players have exactly $m_{\text{tier}} = 1.0000$, T20I-only players have $0.9500$, and Emerging-only players have $0.8500$.
- **Acceptance Tests:**
  1. IPL-only batter with 10 wides on strike must have $m_{\text{tier}} = 1.0000$.
  2. Mixed competition player with 100 IPL balls and 100 T20I balls must have $m_{\text{tier}} = \frac{100(1.0) + 100(0.95)}{200} = 0.9750$.
  3. No player multiplier may exceed 1.00 or fall below 0.85 under candidate configuration.

---

#### 3.2 DEF-05: Empirical Bayes Shrinkage Toward Zero vs. Role Mean

- **Existing Code Location:**  
  `crpi_v38/src/crpi_scoring.py`:
  - Batting: lines 160–161
    ```python
    batters['shrinkage_weight'] = batters['hp_matches'] / (batters['hp_matches'] + kp)
    batters['crpi_shrunk'] = batters['shrinkage_weight'] * batters['crpi_raw']
    ```
  - Bowling: lines 304–305
    ```python
    bowlers['shrinkage_weight'] = bowlers['hp_matches'] / (bowlers['hp_matches'] + kp)
    bowlers['crpi_shrunk'] = bowlers['shrinkage_weight'] * bowlers['crpi_raw']
    ```
- **Governing Methodology Equation:**  
  `CRPI v3.8 — Final Master Plan` (Section 10), `CRPI_V3_8_METHODOLOGY_GOVERNANCE_ADDENDUM.md`, and `METHODOLOGY_DECISION_REGISTER.md` (DEC-05 / DEC-10):
  $$w_i = \frac{n_i}{n_i + k_p}$$
  $$CRPI_{\text{adjusted}, i} = w_i \cdot CRPI_{\text{raw}, i} + (1 - w_i) \cdot \mu_{\text{role}}$$
  where $n_i = \text{hp\_matches}_i$, $k_p = 5.0$ (candidate), and $\mu_{\text{role}}$ is the mean raw CRPI of that player's role population.
- **Nature of Defect:**  
  The code multiplied $CRPI_{\text{raw}}$ directly by $w_i$, which implicitly shrank scores toward **zero** ($w_i \cdot CRPI + (1 - w_i) \cdot 0.0$). A player with a terrible raw score ($-2.0$) and small sample size was shrunk toward zero, artificially improving their score, while positive scores were shrunk toward failure rather than role mediocrity.
- **Required Implementation:**
  - Compute role-population means $\mu_{\text{role}}$ across the qualified reference population for each batting and bowling role.
  - Implement full shrinkage formula:
    $$CRPI_{\text{shrunk}, i} = w_i \cdot CRPI_{\text{raw}, i} + (1 - w_i) \cdot \mu_{\text{role}}$$
  - Implement fallback: if a role has $< 5$ qualified players, shrink toward the discipline-wide population mean $\mu_{\text{discipline}}$.
  - Ensure $k_p$ is configurable across $k_p \in \{3, 5, 8, 10\}$ for Phase 5 sensitivity.
- **Mathematical Consequence:**  
  Restores sound Bayesian shrinkage. A player with 1 match and raw CRPI equal to $\mu_{\text{role}}$ has adjusted CRPI exactly equal to $\mu_{\text{role}}$. Negative scores in low-sample regimes shrink toward the role mean, not zero.
- **Acceptance Tests:**
  1. Player with $n = 0$ matches receives exactly $\mu_{\text{role}}$.
  2. Player with $CRPI_{\text{raw}} = \mu_{\text{role}}$ retains exactly $\mu_{\text{role}}$ regardless of $n$.
  3. Low-sample player with negative $CRPI_{\text{raw}} < \mu_{\text{role}}$ has $CRPI_{\text{adj}} > CRPI_{\text{raw}}$ (shrunk upward toward role mean, not downward).

---

#### 3.3 DEF-06: Role Standardisation Contamination & MAD Fallback

- **Existing Code Location:**  
  `crpi_v38/src/crpi_scoring.py`:
  - Batting: lines 132–146
    ```python
    ref_pop = batters[batters['hp_balls'] >= 50]
    mu_imp = ref_pop['impact_rate'].mean()
    sd_imp = ref_pop['impact_rate'].std() ...
    batters['z_impact'] = (batters['impact_rate'] - mu_imp) / sd_imp
    ```
  - Bowling: lines 279–291
    ```python
    ref_pop = bowlers[bowlers['hp_balls'] >= 50]
    mu_imp = ref_pop['impact_rate'].mean()
    sd_imp = ref_pop['impact_rate'].std() ...
    ```
  - Match MAD: lines 114–120 & 263–268
    ```python
    if len(vals) >= 3:
        med = np.median(vals)
        mad = np.median(np.abs(vals - med))
    ...
    default_mad = np.median(list(mad_dict.values())) if len(mad_dict) > 0 else 25.0
    ```
- **Governing Methodology Equation:**  
  `CRPI v3.8 — Final Master Plan` (Sections 9, 10, 11) & DEC-06:
  $$Z_{\text{impact}, i} = \frac{\text{impact\_rate}_i - \mu_{\text{impact}, \text{role}}}{\sigma_{\text{impact}, \text{role}}}$$
  $$MAD_i = \operatorname{median}(|x_{i, m} - \operatorname{median}(x_i)|)$$
  $$CRPI_{\text{raw}} = 0.60 \cdot Z_{\text{impact}} + 0.20 \cdot Z_{\text{resilience}} - 0.20 \cdot Z_{\text{MAD}}$$
- **Nature of Defect:**  
  1. Impact rate standardisation pooled all roles into one monolithic distribution. Powerplay and death specialists face radically different scoring baselines, leading to cross-role contamination.
  2. In MAD fallback, if a player had $< 3$ matches, the code assigned a single global median MAD ($25.0$) rather than their role-specific median MAD.
- **Required Implementation:**
  - Standardise Impact Rate within each role population (requiring $\ge 5$ reference players with $\sigma > 0$; fallback to discipline population if unavailable).
  - Calculate match-level impact $x_{i, m} = \frac{\text{added\_runs}_{i, m}}{\text{balls}_{i, m}} \times 100$ per qualifying match ($\ge 5$ balls for batters, $\ge 6$ balls for bowlers).
  - Compute MAD across independent qualifying matches. If $< 3$ matches, assign role-specific median MAD ($MAD_{\text{role}}$).
  - Standardise MAD within role:
    $$Z_{\text{MAD}, i} = \frac{MAD_i - \mu_{MAD, \text{role}}}{\sigma_{MAD, \text{role}}}$$
  - Directional inversion: Subtract $0.20 \cdot Z_{\text{MAD}}$ so lower dispersion increases CRPI.
- **Mathematical Consequence:**  
  Ensures Finishers are compared against Finishers, Top Order against Top Order, and Death Specialists against Death Specialists. Preserves correct directional effect of consistency.
- **Acceptance Tests:**
  1. Perfectly consistent player (MAD = 0 across 5 matches) receives positive $Z_{\text{MAD\_inv}}$ (above average consistency).
  2. Player with 1 qualifying match receives role median MAD, not 0.
  3. Role standardisation uses role-specific mean and standard deviation.

---

#### 3.4 DEF-13: Role-Stratified Resilience Baseline Bias Against Finishers & Death Bowlers

- **Existing Code Location:**  
  `crpi_v38/src/crpi_scoring.py`:
  - Batting: lines 91–92
    ```python
    batters['hp_sr'] = np.where(batters['hp_balls'] > 0, (batters['hp_runs'] / batters['hp_balls']) * 100.0, 0.0)
    batters['lp_sr'] = np.where(batters['lp_balls'] >= 20, (batters['lp_runs'] / batters['lp_balls']) * 100.0, batters['hp_sr'])
    batters['delta_sr'] = batters['hp_sr'] - batters['lp_sr']
    ```
  - Bowling: lines 243–244
    ```python
    bowlers['hp_econ'] = np.where(bowlers['hp_balls'] > 0, (bowlers['hp_runs_conceded'] / bowlers['hp_balls']) * 6.0, 0.0)
    bowlers['lp_econ'] = np.where(bowlers['lp_balls'] >= 24, (bowlers['lp_runs_conceded'] / bowlers['lp_balls']) * 6.0, bowlers['hp_econ'])
    bowlers['delta_econ'] = bowlers['lp_econ'] - bowlers['hp_econ']
    ```
- **Governing Methodology Equation:**  
  `RESILIENCE_BASELINE_SPECIFICATION.md` & DEC-06 / DEF-13:
  - Three pressure cohorts:
    - Ordinary Low Pressure: $Q < 30.0$
    - Moderate Pressure: $30.0 \le Q < 70.0$
    - High Pressure: $Q \ge 70.0$
    - General Non-High Pressure: $Q < 70.0$ (combines $Q < 30$ and $30 \le Q < 70$)
  - Role-dependent benchmark:
    - Top Order & Middle Order Batters $\rightarrow Q < 30.0$
    - Finishers & Lower/Tail Batters $\rightarrow Q < 70.0$ (General Non-High Pressure)
    - Powerplay Specialists, Middle Specialists, Multi-Phase Bowlers $\rightarrow Q < 30.0$
    - Death Specialists $\rightarrow Q < 70.0$ (General Non-High Pressure)
  - Empirical Bayes Baseline Smoothing ($n_{\text{base}} < 20$ balls):
    $$B_{\text{adjusted}, i} = \frac{n_{\text{base}, i} \cdot B_{\text{player}, i} + 15 \cdot B_{\text{role}}}{n_{\text{base}, i} + 15}$$
    where $k_{\text{res}} = 15$ deliveries.
- **Nature of Defect:**  
  83.1% of qualified Finishers (74/89 players) have $< 20$ balls in $Q < 30$. The code set `lp_sr = hp_sr`, forcing $\Delta SR \equiv 0.0$. This severely penalized elite finishers (e.g. Jadeja, Russell, Shepherd, Axar Patel).
- **Required Implementation:**
  - Segment deliveries into $Q < 30.0$ and $Q < 70.0$.
  - Assign the correct baseline cohort based on role.
  - Apply Empirical Bayes baseline smoothing with $k_{\text{res}} = 15$ for players with $n_{\text{base}} < 20$ balls.
  - Calculate role peer mean $\overline{\Delta \text{Metric}}_{\text{role}}$ across qualified role peers.
  - Compute resilience:
    - Batting: $\text{Resilience}_i = \Delta SR_i - \overline{\Delta SR}_{\text{role}}$
    - Bowling: $\text{Resilience}_i = \Delta \text{Econ}_i - \overline{\Delta \text{Econ}}_{\text{role}}$ (where $\Delta \text{Econ} = \text{Baseline} - \text{HP Econ}$).
- **Mathematical Consequence:**  
  Completely eliminates the Finisher and Death Specialist penalty. Allows Finishers to be judged against their general non-high-pressure baseline ($Q < 70$), providing adequate sample volume and meaningful resilience variance.
- **Acceptance Tests:**
  1. Qualified Finisher with 10 balls in $Q < 30$ and 150 balls in $Q < 70$ uses $Q < 70$ baseline without fallback to 0.
  2. Player with 0 baseline balls receives exactly $B_{\text{role}}$.
  3. Player with 10 baseline balls receives $\frac{10 B_{\text{player}} + 15 B_{\text{role}}}{25}$.
  4. Bowler resilience is positive when high-pressure economy is lower (better) than baseline.

---

#### 3.5 DEF-07: Incomplete Emerging Competition Crossover Metrics

- **Existing Code Location:**  
  `crpi_v38/src/crpi_scoring.py`: lines 380–432 (`analyze_emerging_crossover`)
- **Governing Methodology Equation:**  
  `CROSS_COMPETITION_CALIBRATION_DESIGN.md` & DEC-05:
  - Emerging competitions (Asia Cup Emerging Teams 2024 and Rising Stars 2025) provide supplementary talent discovery evidence.
  - Must report: pressure strike rate, expected vs actual batting runs, batting impact, boundary rate, economy rate, expected vs actual bowler runs, wickets, bowling impact, and senior cricket crossover appearances.
- **Nature of Defect:**  
  The existing crossover function only reported raw ball counts, lacking performance metrics, expected vs actual run differentials, boundary contributions, and economic impact.
- **Required Implementation:**
  - Update `analyze_emerging_crossover` to compute comprehensive batting and bowling pressure metrics using Phase 3.3 decoupled expected baselines.
  - Maintain strict separation: Emerging data informs the supplementary crossover report and enters primary rankings only through primary multi-tier exposure governed by the tier multiplier.
- **Acceptance Tests:**
  1. Crossover report includes expected vs actual runs and impact rates for both 2024 and 2025 tournaments.
  2. No emerging-only player with $< 5$ primary matches enters the primary Top 10 rankings.

---

### 4. Implementation Change Plan

| Module | Planned Function Changes | Key Improvements |
|---|---|---|
| `crpi_v38/src/crpi_scoring.py` | `calculate_batting_crpi` | Fix tier multiplier denominator; role-stratified resilience ($Q < 30$ vs $Q < 70$, $k_{\text{res}} = 15$); role-specific standardisation; role mean shrinkage toward $\mu_{\text{role}}$. |
| `crpi_v38/src/crpi_scoring.py` | `calculate_bowling_crpi` | Direct impact denominator ($N_{\text{impact}}$); role-stratified resilience; role-specific standardisation; role mean shrinkage toward $\mu_{\text{role}}$. |
| `crpi_v38/src/crpi_scoring.py` | `analyze_emerging_crossover` | Full expected-performance and boundary metrics across 2024/2025 tournaments. |
| `crpi_v38/03_crpi_calculator.py` | `main` | Generate experimental outputs in `crpi_v38/outputs/phase4_experimental/`; preserve original output files. |
| `crpi_v38/tests/test_phase4_scoring_shrinkage.py` | New Test Suite | 20 comprehensive unit tests with hand-calculated expected values covering all Phase 4 mandates. |

---
*Audit completed and submitted to project records.*
