# CRPI v3.8 — Master Methodology Governance Addendum
## Binding Technical Specification & Methodological Synthesis Governing Implementation Phases 3 through 6

**Document ID:** CRPI-GOV-ADD-01  
**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Role:** Senior Cricket Data Scientist, Statistical Methodologist, Model Governance Auditor & Python Quantitative Engineer  
**Date:** November 2026  
**Governing Charter:** `CRPI v3.8 — Final Master Plan`  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Binding Technical Charter for Phases 3–6)**  

---

### 1. Purpose, Governance Authority & Self-Approval Ban

The `CRPI v3.8 — Final Master Plan` is the foundational analytical charter for this project. Following the forensic code audit, Implementation Phase 1 (Environment & Data Pathing), Implementation Phase 2 (Match-State Reconstruction & Bowling Roles), and Phase 2.1 (Independent Audit & Edge-Case Verification), several critical ambiguities, implicit assumptions, and mathematical decouplings were identified, audited, and mathematically formulated.

**Governance Principle:**  
The development and auditing agent **cannot self-approve methodological decisions**. This document does not declare itself self-approved; rather, it serves as the **formal proposed technical specification** submitted to the Project Owner for authorization prior to commencing Implementation Phase 3. The original Master Plan remains preserved and unmodified.

---

### 2. Alignment Between Analytical Stages and Engineering Repair Phases

To ensure total traceability between cricket methodology and software engineering, the six-phase repair roadmap maps directly to the original four execution stages:

| Engineering Repair Phase | Master Plan Stage | Python Script Target | Primary Governance Deliverable | Core Technical Mandate | Governance Status |
|---|---|---|---|---|:---:|
| **Phase 1 (Completed)** | Supporting Infrastructure | `config.py`, `requirements.txt` | `PHASE_1_IMPLEMENTATION_REPORT.md` | Data path resolution (`Data/`), pinned dependencies, test harness | Verified |
| **Phase 2 & 2.1 (Completed)** | Stage 01: ETL & State Engine | `01_etl_state.py`, `etl_utils.py` | `PHASE_2_IMPLEMENTATION_REPORT.md`, `PHASE_2_1_AUDIT_REPORT.md` | Dynamic scheduled balls, balls remaining bounds, multi-phase bowler classification, ICC proportional phases | Verified |
| **Phase 2.2 / 2.2.1 (Current)** | Methodology Governance | All Governance Markdown Specs | `CRPI_V3_8_METHODOLOGY_GOVERNANCE_ADDENDUM.md` | Policy adjudication, expected outcome decoupling, calibration design, baseline locks | **Submitted for Approval** |
| **Phase 3 (Next)** | Stage 02: Baselines & Pressure | `02_baselines_pressure.py`, `pressure_engine.py` | `EXPECTED_PERFORMANCE_SPECIFICATION.md` | Deconstruct `expected_runs` into separate team, batter, and bowler outcomes; illegal ball debit accounting | Pending Approval |
| **Phase 4 (Pending)** | Stage 03: CRPI Scoring & Reliability | `03_crpi_calculator.py`, `crpi_scoring.py` | `RESILIENCE_BASELINE_SPECIFICATION.md`, `CROSS_COMPETITION_CALIBRATION_DESIGN.md` | Role-population shrinkage $\mu_{\text{role}}$, MAD directional inversion, role-stratified resilience, tier multipliers | Pending Approval |
| **Phase 5 (Pending)** | Stage 04: Validation & Sensitivities | `04_validation_output.py` | Sensitivity grids & Bootstrap CSVs | Match-level bootstrap, out-of-time validation (2025–2026), sensitivity grids ($k$, weights, thresholds, tiers) | Pending Approval |
| **Phase 6 (Final)** | Submission & Executive Synthesis | Final Submission Package | `FINAL_CRPI_V3_8_REPORT.pdf` & Dropdown Selectors | 14-page methodology report, Top 10 rankings lock, player case studies, Red-Team audit | Pending Approval |

---

### 3. Summary of Governance Amendments

#### Amendment 1: Primary Match Eligibility Policy (DEC-01)
- **Governing Recommendation**: **Policy A (Strict 20-Over Primary Population)** is recommended for approval.
- **Primary Population**: Standard scheduled 20-over matches without DLS or revised targets ($N = 826$ matches, 195,248 deliveries, 881 unique batters, 640 unique bowlers).
- **Supplementary Analytical Dataset**: Retains all 41 shortened, DLS, and abandoned matches with delivery data for talent discovery, case studies, and state-engine stress testing. (Plus 16 abandoned pre-toss fixtures = 883 total matches).
- **Marginal Fixture Evidence**: Matches 15410, 39985, and 41975 are abandoned/no-result games containing only 195 total deliveries and 0 additional players; their exclusion from primary rankings eliminates partial-match distortion without losing any player evidence.

#### Amendment 2: Decoupling of Three Expected-Performance Outcomes (DEC-02, DEC-03)
- **Monolithic `expected_runs` Retired**: Replaced by three dedicated models:
  1. `expected_team_runs`: Predicts total delivery runs ($runs + extras$). Used exclusively for match-state par and chase difficulty.
  2. `expected_batter_runs`: Predicts runs off the bat ($runs$). Population = balls faced (`extras_type != 'wide'`).
  3. `expected_bowler_runs`: Predicts bowler chargeable runs on legal deliveries. Illegal deliveries (wides/no-balls) receive 0.0 expected credit and incur an immediate $-1.0 \times \text{runs}$ debit without incrementing the legal ball counter.
- **Lookup Architecture**: Preserves 4-level hierarchy (Global Phase $\to$ Tier $\times$ Phase $\to$ Tier $\times$ Inn $\times$ Phase $\to$ Tier $\times$ Inn $\times$ Phase $\times$ Resource State) with parent-mean smoothing $k = 30$ ($k \in \{15, 30, 60\}$).
- **Expanding Historical Windows**: Strictly enforced; 2022 serves as the initial burn-in reference; 2023–2026 evaluate only on strictly prior historical data.

#### Amendment 3: Historical Playing Conditions & Overs Arithmetic (DEC-04)
- **Regulatory Matrix**: Audited official BCCI IPL Playing Conditions (2022–2026) and ICC Men's Standard T20I Playing Conditions (2022–2026) with exact URLs and clauses.
- **Exact Cricket Overs Base-6 Arithmetic**:
  $$\text{Cricket Notation } O.B \implies \text{Total Legal Balls} = (O \times 6) + B \quad (B \in \{0, 1, 2, 3, 4, 5\})$$
  Implemented `parse_cricket_overs_to_balls` in `etl_utils.py` and verified across 4 automated unit tests (`test_cricket_arithmetic.py`).
- **Powerplay Schedules**: Proportional Powerplay tables verified against ICC Clause 28.1.2 and IPL Clause 28.1.
- **Phase Distinction**: Clear separation between regulatory fielding restrictions (Powerplay) and behavioral scoring phases (Middle, Death).

#### Amendment 4: Cross-Competition Calibration & Preventing Double Adjustment (DEC-05)
- **Blind Z-Score Pooling Banned**: Prohibited by Master Plan Sections 9.3 and 13 due to scoring environment divergence (IPL 8.46 RPO vs. T20I 7.76 RPO vs. Emerging 7.24 RPO).
- **Layered Calibration Architecture (No Double Adjustment)**:
  1. Contextual Baselines (Level 1 lookup): Adjusts for local tournament scoring pacing.
  2. Tier Multipliers ($1.00 / 0.95 / 0.85$): Adjusts for opposition bowling/batting attack quality.
  3. Bayesian Role Shrinkage ($n / (n + k_p)$): Adjusts strictly for statistical sample size uncertainty, applied **strictly once** at the composite scoring stage.
- **Experimental Candidate Status**: Both the competition tier multipliers ($1.00 / 0.95 / 0.85$) and the shrinkage parameter ($k_p = 5.0$) are formally designated as **experimental candidates** rather than empirically optimal constants. Sensitivity across $k_p \in \{3.0, 5.0, 8.0, 10.0\}$ and multiplier variations will be evaluated during Phase 5 validation.
- **Four-Model Empirical Comparison Grid (Phase 5)**:
  - **Model A (Pure Baselines)**: Contextual baselines active; tier multipliers disabled (uniform $m_{\text{tier}} = 1.00$); Bayesian shrinkage disabled ($w_{\text{shrink}} \equiv 1.00$, $k_p = 0.0$).
  - **Model B (Baselines + Multipliers)**: Contextual baselines active; tier multipliers active ($m_{\text{tier}} \in \{1.00, 0.95, 0.85\}$); Bayesian shrinkage disabled ($w_{\text{shrink}} \equiv 1.00$, $k_p = 0.0$).
  - **Model C (Baselines + Shrinkage)**: Contextual baselines active; tier multipliers disabled (uniform $m_{\text{tier}} = 1.00$); **Bayesian shrinkage strictly active using actual player-specific shrinkage weights** $w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$ shrinking toward the role mean $\mu_{\text{role}}$. *(Correction Note: Prior draft phrasing of "$w=1.00$ with shrinkage" was mathematically contradictory; Model C uses dynamic player shrinkage $w_{\text{shrink}, i}$ while fixing the competition multiplier $m_{\text{tier}} = 1.00$)*.
  - **Model D (Full Master Plan)**: Contextual baselines active; tier multipliers active ($m_{\text{tier}} \in \{1.00, 0.95, 0.85\}$); Bayesian shrinkage active ($w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$).
- **Emerging Tournament Role**: Formally designated as Supplementary Talent Discovery.

#### Amendment 5: Resilience Baseline Specification & Finisher Calibration (DEC-06, DEF-13)
- **Three-Cohort Segmentation**: Ordinary Low Pressure ($Q < 30.0$), Moderate Pressure ($30.0 \le Q < 70.0$), High Pressure ($Q \ge 70.0$).
- **Terminology**: $Q < 70.0$ is formally defined as **general non-high-pressure exposure**, NOT ordinary low-pressure exposure.
- **Role-Stratified Baseline (Resolving DEF-13)**:
  - Top/Middle Order and Powerplay Specialists: Evaluated against Ordinary Low Pressure ($Q < 30.0$).
  - Finishers, Lower/Tail, and Death Specialists: Evaluated against General Non-High Pressure ($Q < 70.0$).
- **Role-Population Shrinkage**: When a player has $< 20$ baseline balls, baseline is shrunk toward the empirical role-population mean using $k_{\text{res}} = 15$ balls:
  $$\text{adjusted\_baseline} = \frac{n \cdot \text{player\_baseline} + k_{\text{res}} \cdot \text{role\_baseline}}{n + k_{\text{res}}}$$
  Empirical testing proves $k_{\text{res}} = 15$ stabilizes standard deviation (22.62) while preserving individual player signals. This baseline adjustment is strictly local to resilience and independent of final CRPI match shrinkage.

#### Amendment 6: Source File Reconciliation (DEC-07)
- **Seven vs. Six Discrepancy Resolved**: The competition problem statement described seven conceptual entities (`ball-by-ball`, `competitions`, `teams`, `players`, `matches`, `playing XIs`, `mappings`). The distributed archive packaged player metadata inside `competition_team_player_mapping.csv`, delivering six physical CSV files. All six files are configured and verified.

---

### 4. Technical Mandates for Implementation Phase 3 (Next Step)

Implementation Phase 3 will execute **Stage 02 (Baselines and Pressure Engine)** upon Project Owner sign-off:
1. **Target Files**:
   - `crpi_v38/02_baselines_pressure.py`
   - `crpi_v38/src/pressure_engine.py`
   - `crpi_v38/tests/test_phase3_expected_baselines.py`
2. **Mandatory Deliverables**:
   - Deconstruct lookup functions to output `expected_team_runs`, `expected_batter_runs`, and `expected_bowler_runs`.
   - Implement $-1.0 \times \text{runs}$ debit for illegal bowling deliveries (wides/no-balls) with zero legal delivery credit.
   - Author comprehensive automated unit tests verifying that all lookups respect expanding chronological windows and parent-mean smoothing ($k = 30$).
3. **Strict Constraints**:
   - Do **not** modify `crpi_scoring.py` or CRPI scoring weights.
   - Do **not** regenerate official ranking CSVs in `crpi_v38/outputs/`.
   - Ensure 100% of existing 39 unit tests continue to pass.

---

### 5. Technical Mandates for Implementation Phase 4

Implementation Phase 4 will execute **Stage 03 (CRPI Calculator)**:
1. **Target Files**:
   - `crpi_v38/03_crpi_calculator.py`
   - `crpi_v38/src/crpi_scoring.py`
   - `crpi_v38/tests/test_phase4_scoring_shrinkage.py`
2. **Mandatory Equations**:
   - **Batting CRPI** ($60\%$ Impact, $20\%$ Resilience, $20\%$ Repeatability MAD):
     $$\text{CRPI}_{\text{raw}} = 0.60 \cdot Z_{\text{impact}} + 0.20 \cdot Z_{\text{resilience}} - 0.20 \cdot Z_{\text{MAD}}$$
   - **Bowling CRPI** ($60\%$ Impact, $20\%$ Resilience, $20\%$ Repeatability MAD):
     $$\text{CRPI}_{\text{raw}} = 0.60 \cdot Z_{\text{impact}} + 0.20 \cdot Z_{\text{resilience}} - 0.20 \cdot Z_{\text{MAD}}$$
   - **Bayesian Role-Population Shrinkage**:
     $$\text{CRPI}_{\text{adj}} = \left(\frac{n_{\text{matches}}}{n_{\text{matches}} + k_p}\right) \text{CRPI}_{\text{raw}} + \left(1 - \frac{n_{\text{matches}}}{n_{\text{matches}} + k_p}\right) \mu_{\text{role}}$$
     where shrinkage is strictly toward the **role mean** $\mu_{\text{role}}$, never toward zero.
   - **Dispersion Inversion**: $Z_{\text{MAD}}$ is subtracted so that lower dispersion (greater consistency across matches) increases CRPI.

---

### 6. Technical Mandates for Implementation Phase 5 & Phase 6

1. **Phase 5 (Validation & Sensitivity)**:
   - Full match-level bootstrap (1,000 iterations).
   - Sensitivity testing across:
     - Pressure thresholds: $Q \in \{65, 70, 75, 80\}$.
     - Lookup smoothing: $k \in \{15, 30, 60\}$.
     - CRPI weights: $(0.60/0.20/0.20)$, $(0.50/0.25/0.25)$, $(0.70/0.15/0.15)$, $(0.55/0.30/0.15)$.
     - Four-model calibration matrix (Models A, B, C, D) and shrinkage grid $k_p \in \{3.0, 5.0, 8.0, 10.0\}$.
   - Out-of-time evaluation on 2025 and 2026 seasons.
2. **Phase 6 (Final Submission & Methodology Report)**:
   - Generate official Top 10 Batters and Top 10 Bowlers rankings.
   - Generate player evidence profiles and Red-Team case studies.
   - Author the 14-page comprehensive methodology report conforming to Rajasthan Royals SupeRR Selector Round 1 requirements.

**Status:** **PHASE 3 SIGNED OFF & APPROVED BY PROJECT OWNER (2026-11-18)**  
- **Approved for Phase 3 Execution:** DEC-01 (Policy A Eligibility), DEC-02 (Decoupled Expected Models), DEC-03 (Illegal Delivery Attribution), and the Phase 3 Expected-Performance Specification.  
- **Approved for Implementation & Subsequent Validation:** DEC-05 (Four-Model Comparison with Model C Dynamic Shrinkage Correction) and DEC-06 (Role-Stratified Resilience Baseline).  
- **Mandate:** Implementation Phase 4 requires separate project-owner authorization before initiation.
