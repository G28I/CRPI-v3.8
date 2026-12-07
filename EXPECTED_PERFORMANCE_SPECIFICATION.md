# CRPI v3.8 — Expected-Performance Specification
## Architectural Decoupling of Team, Batter, and Bowler Expected Outcomes & Normalized Run-Attribution Mapping

**Document ID:** CRPI-GOV-AME-02  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Reference:** `CRPI v3.8 — Final Master Plan` (Sections 4, 8, 9, 18); Forensic Defects DEF-01, DEF-02  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Governing Specification for Phase 3)**  

---

### 1. Architectural Overview & Forensic Context

In the pre-audit pipeline, a single monolithic column (`expected_runs`) modeled team total runs conceded on a delivery (`total_delivery_runs`) and was applied to evaluate both individual batters and individual bowlers:
- **DEF-01 (Batting Inflation/Deflation)**: Batter-credited runs off the bat (`batter_runs`) were compared against total expected team runs (which included extras such as wides, leg-byes, byes, and penalties). This artificially deflated batter added value because the benchmark expected runs that batters could not possibly score.
- **DEF-02 (Bowling Extras Distortions)**: Bowlers were evaluated on runs conceded, but wides were treated as legal deliveries with positive expected credit, artificially crediting bowlers with "prevented runs" when conceding wides.

This specification completely resolves DEF-01 and DEF-02 by formally defining:
1. **Three strictly normalized output fields**: `batter_runs`, `team_runs`, and `bowler_chargeable_runs`.
2. **Exhaustive raw-to-normalized column mapping** covering all forms of legal deliveries, extras, and boundaries.
3. **Three separate, statistically independent expected-performance models**:
   - `expected_team_runs`: Used exclusively for match-state trajectory modeling, dynamic par projections, and chase difficulty calculations.
   - `expected_batter_runs`: Used exclusively for evaluating individual batting pressure impact.
   - `expected_bowler_runs`: Used exclusively for evaluating individual bowling pressure impact.

---

### 2. Normalized Run-Attribution Mapping

Every delivery in `ball_by_ball.csv` is mapped unambiguously from the raw source columns (`runs`, `extras_type`, `extras1_runs`, `extras_2_runs`) into three normalized quantities:

#### Table 1: Raw Column to Normalized Metric Concordance

| Delivery Scenario | Raw `runs` | Raw `extras_type` | Raw `extras1_runs` | Raw `extras_2_runs` | Normalized `batter_runs` | Normalized `team_runs` | Normalized `bowler_chargeable_runs` | Legal Delivery? | Ball Faced by Striker? | Bowler Prevented Run Equation |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **Standard Dot Ball** | 0 | `NaN` | 0 | 0 | **0** | **0** | **0** | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - 0$ |
| **Standard Runs off Bat** | 1, 2, 3, 4, 6 | `NaN` | 0 | 0 | **$R$** | **$R$** | **$R$** | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - R$ |
| **Standard 1-Run Wide** | 0 | `'wide'` | 1 | 0 | `NaN` (Excluded) | **1** | **1** | **No** | **No** | $0.0 - 1.0 = \mathbf{-1.00}$ (Debit) |
| **Wide + Byes (e.g. 5 Wides)** | 0 | `'wide'` | 1 | 4 | `NaN` (Excluded) | **5** | **5** | **No** | **No** | $0.0 - 5.0 = \mathbf{-5.00}$ (Debit) |
| **No-Ball (Overstep Dot)** | 0 | `'Overstep'` | 1 | 0 | **0** | **1** | **1** | **No** | **Yes** | $0.0 - 1.0 = \mathbf{-1.00}$ (Debit) |
| **No-Ball + 1 Run off Bat** | 1 | `'Overstep'` | 1 | 0 | **1** | **2** | **2** | **No** | **Yes** | $0.0 - 2.0 = \mathbf{-2.00}$ (Debit) |
| **No-Ball + Boundary 6** | 6 | `'Overstep'` | 1 | 0 | **6** | **7** | **7** | **No** | **Yes** | $0.0 - 7.0 = \mathbf{-7.00}$ (Debit) |
| **No-Ball + 4 Byes** | 0 | `'Overstep'` | 1 | 4 | **0** | **5** | **1** *(Bat/NB only)* | **No** | **Yes** | $0.0 - 1.0 = \mathbf{-1.00}$ (Debit) |
| **1 Leg-Bye** | 0 | `'legbyes'` | 1 | 0 | **0** | **1** | **0** *(Uncharged)* | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - 0$ |
| **4 Leg-Byes (Boundary)** | 0 | `'legbyes'` | 4 | 0 | **0** | **4** | **0** *(Uncharged)* | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - 0$ |
| **1 Bye** | 0 | `'byes'` | 1 | 0 | **0** | **1** | **0** *(Uncharged)* | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - 0$ |
| **4 Byes (Boundary)** | 0 | `'byes'` | 4 | 0 | **0** | **4** | **0** *(Uncharged)* | **Yes** | **Yes** | $\widehat{\mathbb{E}}[\text{bowler\_runs}] - 0$ |
| **5 Penalty Runs** | 0 | `'Penalty'` | 5 | 0 | `NaN` (Excluded) | **5** | **0** *(Uncharged)* | **No** | **No** | Uncharged to bowler |

#### Mathematical Guarantees:
1. **Zero Double Counting**: Each component of run scoring is attributed to exactly one responsible actor (striker vs. bowler vs. fielding extras).
2. **Zero Positive Credit on Illegal Balls**: Because illegal deliveries (wides and no-balls) have an expected baseline of identically 0.0, a bowler can **never** receive positive prevented runs credit from conceding an extra.
3. **Exact Debit Penalty**: A standard 1-run wide debits the bowler exactly $-1.00$ runs. Additional runs conceded on wides (e.g. 5 wides) debit the bowler $-5.00$ runs.

---

### 3. The Three Independent Expected-Performance Models

#### 3.1 Model 1: `expected_team_runs`
- **Statistical Quantity**: Total delivery runs scored by the batting team:
  $$\text{team\_runs}_i = \text{runs}_i + \text{extras1\_runs}_i + \text{extras\_2\_runs}_i$$
- **Population**: All legal and illegal deliveries bowled in the match ($N_{\text{all}} = 195,248$).
- **Lookup Conditioning**: Competition Tier $\times$ Innings $\times$ Phase $\times$ Resource State.
- **Application**:
  - Innings 1: Dynamic final score projection ($\text{pre\_runs} + \sum \widehat{\mathbb{E}}[\text{team\_runs}]$); par deficit.
  - Innings 2: Expected required scoring rate relative to empirical pacing; chase difficulty index.

#### 3.2 Model 2: `expected_batter_runs`
- **Statistical Quantity**: Runs scored directly off the bat by the striker:
  $$\text{batter\_runs}_i = \text{runs}_i$$
- **Population**: Strictly filtered to deliveries faced by the striker:
  $$\text{is\_ball\_faced}_i = (\text{extras\_type}_i \neq \text{'wide'})$$
  *(Note: Striker faces no-balls, byes, and leg-byes; striker does not face wides).*
- **Batting Added Value on Delivery $i$**:
  $$\text{batting\_added}_i = \left(\text{batter\_runs}_i - \widehat{\mathbb{E}}[\text{batter\_runs}]_i\right) - W_{\text{out}} \times \left(\text{is\_batter\_out}_i - \widehat{\mathbb{E}}[\text{batter\_out}]_i\right)$$
  where $W_{\text{out}} = 10.0$ runs, and $\widehat{\mathbb{E}}[\text{batter\_out}]_i$ is the hierarchical probability of striker dismissal.

#### 3.3 Model 3: `expected_bowler_runs`
- **Statistical Quantity**: Runs charged against the bowler on legal deliveries:
  $$\text{bowler\_chargeable\_runs}_i = \text{runs}_i + \begin{cases} \text{extras1\_runs}_i + \text{extras\_2\_runs}_i & \text{if } \text{extras\_type}_i \in \{\text{'wide'}, \text{'Overstep'}\} \\ 0 & \text{otherwise} \end{cases}$$
- **Population for Expected Baseline**: Modeled strictly on **legal deliveries** ($\text{is\_legal}_i = \text{True}$):
  $$\widehat{\mathbb{E}}[\text{bowler\_runs}]_i = \text{Hierarchical Lookup on Legal Deliveries}$$
- **Illegal Delivery Debit Accounting**:
  For an illegal delivery ($\text{is\_legal}_i = \text{False}$):
  $$\text{bowling\_prevented}_i = 0.0 - \text{bowler\_chargeable\_runs}_i = -1.0 \times \text{bowler\_chargeable\_runs}_i$$
  Legal delivery counter does not increment ($\Delta \text{legal\_balls} = 0$).
- **Bowling Prevented Value on Legal Delivery $i$**:
  $$\text{bowling\_prevented}_i = \left(\widehat{\mathbb{E}}[\text{bowler\_runs}]_i - \text{bowler\_chargeable\_runs}_i\right) + W_{\text{wkt}} \times \left(\text{is\_bowler\_wkt}_i - \widehat{\mathbb{E}}[\text{bowler\_wkt}]_i\right)$$
  where $W_{\text{wkt}} = 10.0$ runs, and $\widehat{\mathbb{E}}[\text{bowler\_wkt}]_i$ is the hierarchical probability of credited bowler wicket.

---

### 4. Hierarchical Parent-Mean Smoothing & Expanding Windows

For all three models, cells in the 4-dimensional tensor $(T, I, P, R)$ are smoothed toward their immediate parent distribution using the fixed heuristic specified in Master Plan Section 8.3:

$$\widehat{\mu}_L = \frac{n_L \cdot \bar{y}_L + k \cdot \widehat{\mu}_{L-1}}{n_L + k}$$

- **Smoothing Heuristic**: Initial $k = 30$ deliveries; sensitivity testing grid $k \in \{15, 30, 60\}$.
- **Hierarchy Structure**:
  $$\text{Level 3 } (T, I, P, R) \xrightarrow{\text{smooths to}} \text{Level 2 } (T, I, P) \xrightarrow{\text{smooths to}} \text{Level 1 } (T, P) \xrightarrow{\text{smooths to}} \text{Level 0 } (P)$$
- **Strict Expanding Historical Windows**:
  - Year 2022 serves as the initial reference calibration burn-in.
  - Years 2023–2026 strictly utilize historical data prior to the evaluated calendar year ($\text{year} < Y$). No future match data enters an earlier match's expected baseline.

---

### 5. Validation Acceptance Criteria for Phase 3 Execution

During Implementation Phase 3, the following automated checks must be satisfied:
1. `expected_team_runs`, `expected_batter_runs`, and `expected_bowler_runs` are verified as separate series.
2. For all 7,714 wides: `expected_batter_runs` is NaN/excluded; bowler prevented runs is exactly $-1.0 \times \text{runs}$.
3. Byes and leg-byes produce 0 bowler-chargeable runs.
4. All unit tests in `crpi_v38/tests/test_phase3_expected_baselines.py` pass with 100% compliance.

**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL PRIOR TO PHASE 3 EXECUTION.**
