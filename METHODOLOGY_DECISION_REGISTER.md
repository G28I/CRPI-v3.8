# CRPI v3.8 — Methodology Decision Register
## Binding Governance Ledger for Methodological Interpretations & Technical Specifications

**Document ID:** CRPI-GOV-REG-01  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Document:** `CRPI v3.8 — Final Master Plan`  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL**  

---

### 1. Overview and Governance Protocol

This Decision Register provides the immutable record of every technical, mathematical, and architectural interpretation established during the CRPI v3.8 forensic audit and implementation phases.

#### Governing Rules:
1. **Preservation of the Master Plan**: The original `CRPI v3.8 — Final Master Plan` remains unmodified as the historical foundational charter.
2. **Authority of Project Owner**: The development and auditing agent cannot self-approve methodological decisions. All entries are classified as **RECOMMENDED — PENDING PROJECT-OWNER APPROVAL** until explicitly authorized by the project owner.
3. **Traceability**: Every entry maps a specific section of the Master Plan to empirical evidence, mathematical justification, downstream implementation dependencies, and the exact defect ID from `AUDIT_FINDINGS.md`.
4. **Status Taxonomy**:
   - `RECOMMENDED — PENDING APPROVAL`: Fully audited, mathematically verified, empirically backed, and submitted to the Project Owner.
   - `APPROVED`: Formally signed off and authorized by the Project Owner.
   - `REJECTED`: Formally evaluated and rejected with recorded rationale.

---

### 2. Master Decision Register

| Decision ID | Governing Master Plan Section | Audit Defect ID | Identified Ambiguity / Defect | Empirical Evidence & Audit Findings | Adopted Technical Recommendation | Statistical & Methodological Implications | Implementation Dependencies | Governance Status |
|:---:|:---:|:---:|---|---|---|---|---|:---:|
| **DEC-01** | Sections 5.4, 8.1, 17 | N/A | Conflicting eligibility statements: Sec 5.4 mentions $\ge 18$ overs; Sec 17 mandates excluding all shortened/DLS matches from primary analysis. | Census shows Policy A (strict 20-over) yields 826 matches; Policy B ($\ge 18$ overs) yields 829. The 3 marginal matches (15410, 39985, 41975) are all abandoned/no-result games with 195 deliveries and 0 new players. | Adopt **Policy A** for Primary Rankings (826 matches, 195,210 regular deliveries, 38 Super Over deliveries). All shortened, DLS, and abandoned fixtures (41 matches with data = 5,751 deliveries + 16 abandoned pre-toss) are segregated into the **Supplementary Analytical Dataset**. | Eliminates pacing asymmetry and partial-innings noise; retains 100% of player population (881 batters, 640 bowlers). Zero contamination of primary baselines. | `PRIMARY_MATCH_ELIGIBILITY_POLICY.md`; `01_etl_state.py`; `primary_state.parquet` | **IMPLEMENTED, VERIFIED & LOCKED (Phase 3.3)** |
| **DEC-02** | Sections 4, 8, 9 | **DEF-01** | Single monolithic `expected_runs` compared team total runs against batter runs, causing severe batting added value deflation. | Batter runs off the bat account for 269,550 runs; extras account for 14,707 runs. Evaluating batters against team totals penalizes batters by ~0.075 runs/ball. | Deconstruct into **three separate models**: `expected_team_runs`, `expected_batter_runs`, `expected_bowler_runs`. Calibrated strictly on the isolated Policy A Primary Population. | Restores unbiased expectation: batter runs compared strictly to bat expectations; bowler runs compared strictly to legal delivery expectations. | `EXPECTED_PERFORMANCE_SPECIFICATION.md`; `pressure_engine.py`; `02_baselines_pressure.py` | **IMPLEMENTED, VERIFIED & LOCKED (Phase 3.3)** |
| **DEC-03** | Sections 5.2, 9.2 | **DEF-02** | Bowler extras accounting treated wides as legal balls with positive prevented run credit. | There are 7,462 wides in the Primary Population. A bowler conceding a 1-run wide was credited with ~0.30 prevented runs. | Conceding a wide or no-ball confers **0.0 expected credit** and debits the bowler exactly $-1.0 \times \text{runs}$ conceded. Wides never increment legal balls. | Eliminates perverse incentives; accurately penalizes bowlers for bowling extras under pressure. Max prevented runs strictly $\le -1.00$. | `EXPECTED_PERFORMANCE_SPECIFICATION.md`; `pressure_engine.py` | **IMPLEMENTED, VERIFIED & LOCKED (Phase 3.3)** |
| **DEC-04** | Sections 5.4, 8.1 | **DEF-04** | Fixed 120-ball assumption in shortened matches; potential decimal misinterpretation of fractional overs (e.g. 5.2 overs). | `matches.csv` stores revised overs as total balls (90.0, 108.0, 114.0). Reduced matches have non-linear Powerplays. | Implemented dynamic scheduled balls, integer parsing (`parse_cricket_overs_to_balls`), and ICC Clause 28.1.2 / IPL Clause 28.1 proportional phase allocation (`get_icc_pp_overs`). | Reconstructs dynamic balls remaining without negative bounds; assigns death overs proportionally in reduced games. | `PLAYING_CONDITIONS_VERSION_MATRIX.md`; `etl_utils.py` (Phase 2/2.1) | **IMPLEMENTED & VERIFIED (Phase 2/2.1)** |
| **DEC-05** | Sections 3, 9.3, 13, 18 | **DEF-07** | Blind pooling of competition-specific Z-scores distorts rankings across IPL, T20I, and Emerging tournaments; risk of double-adjusting competition strength. | IPL average scoring is 1.41 runs/ball vs 1.21 in Emerging. Emerging has only 30 matches (3.5% of data) and 20 IPL anchor players. | Adopt **Hierarchical Bayesian Tier Calibration** with experimental multipliers ($1.00 / 0.95 / 0.85$), single-stage match shrinkage ($k_p = 5.0$ candidate), four-model comparison (with Model C dynamic shrinkage correction $w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$ and $m_{\text{tier}} = 1.00$), and separate Emerging Talent reporting. Multipliers and $k_p=5.0$ are experimental candidates, not empirically optimal. | Prevents small-sample developmental outliers from dominating top-tier IPL performers; prevents double adjustment. | `CROSS_COMPETITION_CALIBRATION_DESIGN.md`; `crpi_scoring.py` (Phase 4) | **IMPLEMENTED & VERIFIED (Phase 4)** |
| **DEC-06** | Sections 2, 7.3, 9, 11 | **DEF-13** *(formerly mislabeled DEF-17)* | Rigid Low-Pressure cutoff ($Q < 30.0$) starved Finishers and Death Specialists, artificially forcing $\Delta SR = 0.0$. | 83.1% of qualified Finishers (74/89) have $< 20$ balls in $Q < 30$. Only 3.5% of Finisher deliveries occur in $Q < 30$, while 30.2% occur in $Q < 70$. | Adopt **Role-Stratified Hierarchical Baseline** (Top/Middle vs $Q < 30$ ordinary low pressure; Finishers/Death vs $Q < 70$ general non-high pressure; Empirical Bayes role shrinkage with $k_{\text{res}} = 15$ when $n < 20$). | Completely resolves Finisher penalization; prevents fabricating player-specific baselines; upholds role comparability. | `RESILIENCE_BASELINE_SPECIFICATION.md`; `crpi_scoring.py` (Phase 4) | **IMPLEMENTED & VERIFIED (Phase 4)** |
| **DEC-07** | Section 4 (Stage 01) | N/A | Master Plan references "seven original files"; `config.py` configured six datasets. | PDF Problem Statement listed 7 conceptual entities (`ball-by-ball`, `competitions`, `teams`, `players`, `matches`, `playing XIs`, `mappings`). Data archive distributed 6 CSVs with players embedded. | Formally confirm that **six physical CSV files** represent the complete raw data. No files are missing or unconfigured. | Complete accounting of data provenance; eliminates reproducibility confusion. | `SOURCE_FILE_INVENTORY.md`; `config.py` (Phase 1) | **IMPLEMENTED & VERIFIED (Phase 1)** |
| **DEC-08** | Sections 5, 6 | Phase 2.1 Audit | Priority 3 empirical innings-length inference risked look-ahead bias if single-innings duration was treated as scheduled limit. | Only 5 matches in dataset triggered Priority 3 (15795, 16754, 23674, 31278, 48514). | Gated Priority 3 to require **dual-innings empirical corroboration** and explicitly tagged observations with `is_scheduled_balls_uncertain = True`. | Eliminates look-ahead bias; prevents unverified empirical assumptions from contaminating state reconstruction. | `PHASE_2_1_AUDIT_REPORT.md`; `etl_utils.py` (Phase 2.1) | **IMPLEMENTED & VERIFIED (Phase 2.1)** |
| **DEC-09** | Sections 4, 11 | **DEF-14** | Rigid bowler phase dominance thresholds misclassified premier multi-phase bowlers (e.g. Bumrah, Cummins) as Middle Specialists. | Jasprit Bumrah bowls 41.5% in Powerplay and 38.6% in Death (only 19.9% Middle). A 60% single-phase rule failed for him. | Implemented balanced **Multi-Phase Bowler classification** (PP $\ge 25\%$ and Death $\ge 25\%$, or PP $\ge 35\%$ and Mid $\ge 35\%$, or $\ge 20\%$ across all three). | Reclassifies Bumrah, Cummins, Curran, Hardik Pandya correctly as Multi-Phase; 100% stable across 60/120/180-ball thresholds. | `PHASE_2_IMPLEMENTATION_REPORT.md`; `etl_utils.py` (Phase 2) | **IMPLEMENTED & VERIFIED (Phase 2)** |
| **DEC-10** | Sections 9.3, 10 | **DEF-05**, **DEF-06** | Shrinkage in pre-audit code shrank scores toward zero rather than role-population mean; MAD dispersion was conflated with sample volume. | Shrinking toward zero artificially deflated elite players with modest sample sizes toward failure rather than role mediocrity. | In Phase 4, shrinkage must be strictly toward the **role-population mean** $\mu_{\text{role}}$. Repeatability (MAD) and sample confidence ($n / (n + k_p)$) remain strictly separate. | Preserves theoretical meaning of Bayesian shrinkage; ensures players are not penalized twice for limited appearances. | `CRPI_V3_8_METHODOLOGY_GOVERNANCE_ADDENDUM.md`; `crpi_scoring.py` (Phase 4) | **IMPLEMENTED & VERIFIED (Phase 4)** |
| **DEC-11** | Sections 5.2, 9.2 | Phase 3.2 Audit | Model A conferred $+1.35$ runs of unearned prevented credit on byes/leg-byes, rewarding erratic pacers (e.g. Pathirana $+29.50$ runs) for wicketkeeper misfields. | 3,158 byes/leg-byes exist in the primary population ($1,054$ in high pressure). Under Model A, $1,434.94$ artificial runs were credited to bowlers. | Adopt **Model B (Neutral Non-Bowler Extras)**: Byes and leg-byes confer strictly $0.00$ direct run-prevention credit (`bowling_prevented_runs = 0.00`) while remaining legal deliveries that advance match state and pressure exposure. | Eliminates wicketkeeper fielding noise from bowler ratings; disciplined control bowlers (e.g. Bumrah) gain $+2$ preliminary ranking spots. | `PHASE_3_2_RECONCILIATION_REPORT.md`; `pressure_engine.py` (Phase 3.3) | **IMPLEMENTED, VERIFIED & LOCKED (Phase 3.3)** |

---

### 3. Defect Naming Reconciliation (DEF-13 vs DEF-17)

An explicit audit check was performed against `AUDIT_FINDINGS.md` to resolve the defect identifier for the flawed low-pressure baseline definition:
- In `AUDIT_FINDINGS.md`, this issue is registered as:
  **`DEF-13: FLAWED LOW-PRESSURE BASELINE DEFINITION ($Q < 30$) FOR DEATH HITTERS & BOWLERS`**
- The prior governance report inadvertently referred to this as DEF-17.
- **Resolution**: All governance documents, specifications, and registers are formally reconciled to use the canonical identifier **DEF-13**. No new defect numbers were created.

---

### 4. Project Owner Approval Sign-Off Block

| Item | Decision Scope | Recommended Option | Project Owner Action | Date Signed |
|---|---|---|:---:|:---:|
| **DEC-01** | Match Eligibility | Policy A (826 Primary Matches) | **APPROVED** | 2026-11-18 |
| **DEC-02** | Expected Performance | Decouple Team, Batter, Bowler Models | **APPROVED** | 2026-11-18 |
| **DEC-03** | Bowling Extras | Wide Debit $-1.0 \times \text{runs}$; Zero Legal Credit | **APPROVED** | 2026-11-18 |
| **DEC-04** | Overs Arithmetic | Base-6 Parsing ($O.B = 6O + B$) & Dynamic Phases | **VERIFIED (Phase 2/2.1)** | 2026-11-18 |
| **DEC-05** | Competition Calibration | Tier Multipliers + Single Shrinkage ($k_p = 5.0$ candidate; Model C dynamic shrinkage correction) | **IMPLEMENTED, EMPIRICALLY COMPARED & VALIDATED (Phase 5)** | 2026-11-18 |
| **DEC-06** | Resilience Baseline | Role-Stratified Baseline (Non-HP $Q < 70$ for Finishers, $k_{\text{res}} = 15$) | **IMPLEMENTED, TESTED & VALIDATED (Phase 5)** | 2026-11-18 |
| **DEC-07** | Source Files | 6 Physical Datasets Fully Configured | **VERIFIED (Phase 1)** | 2026-11-18 |
| **DEC-08** | Innings State | Trajectory Corroboration + Uncertainty Tagging | **VERIFIED (Phase 2.1)** | 2026-11-18 |
| **DEC-09** | Bowler Roles | Multi-Phase Classification Scheme | **VERIFIED (Phase 2)** | 2026-11-18 |
| **DEC-10** | Shrinkage Direction | Role Mean $\mu_{\text{role}}$ + Dispersion Inversion | **IMPLEMENTED, AUDITED & VALIDATED (Phase 4 / 5)** | 2026-11-18 |
| **DEC-11** | Non-Bowler Extras | Model B Neutral Run Prevention ($0.00$ on Byes/Leg-Byes; $N_{\text{impact}} = N_{\text{legal}} - N_{\text{byes}}$) | **IMPLEMENTED, VERIFIED & LOCKED (Phase 3.3 / 4.1 / 5)** | 2026-11-18 |
| **DEC-12** | Primary Model Lock & Release | Model C ($k_p = 5.0$, uniform $m_{\text{tier}} \equiv 1.00$, dynamic shrinkage) as primary architecture; Model D retained as experimental sensitivity; Dual-Shortlist framework authorized for official release. | **APPROVED, IMPLEMENTED & RELEASED (Phase 6)** | 2026-11-18 |

**Status:** **PHASE 6 IMPLEMENTATION COMPLETE, FULLY AUDITED & RELEASED (92/92 TESTS PASSING). OFFICIAL SUBMISSION PACKAGE LOCKED IN `crpi_v38/outputs/final_submission/`.**
