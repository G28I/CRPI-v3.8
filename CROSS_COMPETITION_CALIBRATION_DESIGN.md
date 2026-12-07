# CRPI v3.8 — Cross-Competition Calibration Design
## Empirical Anchor Analysis, Scale Equating & Preventing Double Adjustment

**Document ID:** CRPI-GOV-AME-04  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Reference:** `CRPI v3.8 — Final Master Plan` (Sections 3, 9.3, 13, 18); Forensic Defect DEF-07  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Governing Design for Phase 4 & Phase 5)**  

---

### 1. The Methodological Challenge & Risk of Double Adjustment

A primary concern in sports rating systems spanning multiple competition tiers (IPL, T20Is, and Emerging Asia Cups) is avoiding two opposing pitfalls:
1. **The Fallacy of Blind Z-Score Pooling**: Treating an unadjusted $Z = +2.5$ in an emerging tournament as mathematically identical to $Z = +2.5$ in the IPL.
2. **The Danger of Double Adjustment**: Applying multiple overlapping penalties for the same underlying competition difference (e.g. adjusting expected runs for competition tier, then discounting added value by a tier multiplier, then applying a tournament-specific penalty, and finally applying sample-size shrinkage).

The `CRPI v3.8 — Final Master Plan` established clear safeguards:
- **Section 9.3**: *"The primary ranking must be placed on a defensible common comparison scale across competitions. Competition-specific Z-scores must not be pooled blindly."*
- **Section 10**: *"Apply ONE adjustment to the raw CRPI score: Weight = n / (n + k_p). Do not apply a second volume penalty inside repeatability."*
- **Section 13**: *"If the emerging competitions cannot be reliably calibrated to a common performance scale, preserve them as supplementary evidence and do not allow a local emerging-tournament Z-score to dominate the overall ranking."*
- **Section 18 Safeguards**: *"No double penalty: MAD measures consistency; sample shrinkage measures evidence volume."*

This document provides the formal mathematical design ensuring that competition differences are accounted for cleanly **without double adjustment**.

---

### 2. Deconstructing the Layers of Adjustment

To prevent double adjustment, we explicitly define the unique statistical purpose of each modeling layer:

| Modeling Layer | Mathematical Mechanism | Target Phenomenon | Does it Overlap with Other Layers? |
|---|---|---|---|
| **Layer 1: Contextual Lookup Baseline** | $\mathbb{E}[\text{Metric} \mid \text{Tier}, \text{Innings}, \text{Phase}, \text{Resource}]$ | Pacing & Par Scoring Environment (IPL 8.46 RPO vs. Emerging 7.24 RPO) | **No.** Normalizes performance relative to local tournament scoring conditions. |
| **Layer 2: Competition Tier Multiplier** | $w_{\text{tier}} \in \{1.00, 0.95, 0.85\}$ applied to added value | Quality of Opposition Bowling/Batting Attacks | **No.** Evaluates the difficulty of creating added value against elite vs. developmental attacks. |
| **Layer 3: Single-Stage Sample-Size Shrinkage** | Weight = $n_{\text{matches}} / (n_{\text{matches}} + k_p)$ | Statistical Estimation Variance / Sample Size Uncertainty | **No.** Shrinks small-sample noise toward role mean $\mu_{\text{role}}$. Applied strictly once. |

#### Why These Layers Do Not Double-Adjust:
- **Layer 1 (Baseline)** establishes *par*: scoring 1 run per ball in an IPL death over (par $\approx 10.4$) is poor ($-0.73$ runs/ball), whereas scoring 1 run per ball in an Emerging middle over (par $\approx 7.0$) is closer to average.
- **Layer 2 (Multiplier)** establishes *exchange rate*: adding $+10$ runs over expected against Trent Boult and Jasprit Bumrah in the IPL is worth more cricketing credit than adding $+10$ runs over expected against an unranked developmental attack in an Emerging tournament.
- **Layer 3 (Shrinkage)** addresses *evidence volume*: a player who performed exceptionally in only 3 matches has high estimation uncertainty and must be regularized toward role expectations.

---

### 3. Empirical Four-Model Comparison Design for Phase 5 Validation

To ensure full transparency and prove whether tier multipliers and shrinkage interact appropriately, Implementation Phase 5 must execute an empirical comparison across four alternative calibration specifications:

#### Table 1: Empirical Calibration Model Comparison Matrix

| Model Identifier | Specification Architecture | Layer 1: Contextual Baselines | Layer 2: Competition Tier Multipliers ($m_{\text{tier}}$) | Layer 3: Bayesian Role Shrinkage ($w_{\text{shrink}, i}$) | Analytical Hypothesis Tested |
|---|---|:---:|:---:|:---:|---|
| **Model A** | Pure Contextual Baselines | Active | **Disabled** (Uniform $m_{\text{tier}} = 1.00$ for all) | **Disabled** ($w_{\text{shrink}, i} \equiv 1.00$, $k_p = 0.0$, raw CRPI) | Tests baseline normalization alone without tier weighting or shrinkage. |
| **Model B** | Baselines + Tier Multipliers | Active | **Active** ($m_{\text{tier}} \in \{1.00, 0.95, 0.85\}$) | **Disabled** ($w_{\text{shrink}, i} \equiv 1.00$, $k_p = 0.0$, raw CRPI) | Tests whether tier multipliers alone sufficiently differentiate competition strength. |
| **Model C** | Baselines + Shrinkage | Active | **Disabled** (Uniform $m_{\text{tier}} = 1.00$ for all) | **Active** ($w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$ shrinking to $\mu_{\text{role}}$) | Tests whether sample shrinkage alone accounts for smaller emerging tournament volumes. |
| **Model D (Master Plan)** | Full Three-Layer Architecture | Active | **Active** ($m_{\text{tier}} \in \{1.00, 0.95, 0.85\}$) | **Active** ($w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$ shrinking to $\mu_{\text{role}}$) | The complete Master Plan specification balancing context, opposition quality, and evidence volume. |

> [!IMPORTANT]
> **Mathematical Disambiguation Note (Model C Specification Reconciliation):**  
> In prior draft notes, Model C was occasionally referenced as "$w = 1.00$ with shrinkage." This notation was mathematically contradictory: setting shrinkage weight $w_{\text{shrink}} = 1.00$ eliminates shrinkage entirely ($\text{CRPI}_{\text{shrunk}} = 1.00 \cdot \text{CRPI}_{\text{raw}} + 0 \cdot \mu_{\text{role}}$), reducing the model back to Model A.  
> As formally confirmed by Project Owner sign-off, **Model C disables tier multipliers by setting a uniform competition multiplier $m_{\text{tier}} = 1.00$ across all competitions**, while **strictly activating player-specific Bayesian shrinkage weights** $w_{\text{shrink}, i} = \frac{n_i}{n_i + k_p}$ shrinking each player's raw CRPI toward their empirical role mean $\mu_{\text{role}}$.

#### Reporting Requirements for Phase 5:
1. Compare Spearman rank correlation ($\rho$) of Top 10 batters and Top 10 bowlers across Models A, B, C, and D.
2. Report rank shifts for anchor players who participated across multiple tiers (e.g. Tilak Varma, Abhishek Sharma, Nehal Wadhera).
3. Verify that no player from an Emerging tournament with $< 5$ matches enters the primary Top 10 rankings under Model D.

---

### 4. Player Volume Shrinkage Parameter ($k_p$): Experimental Candidate Protocol

The Master Plan specified an initial shrinkage parameter of $k_p = 5.0$ independent pressure matches:

$$w_{\text{shrink}, i} = \frac{n_{\text{matches}, i}}{n_{\text{matches}, i} + k_p}$$

$$\text{CRPI}_{\text{adjusted}, i} = w_{\text{shrink}, i} \cdot \text{CRPI}_{\text{raw}, i} + (1 - w_{\text{shrink}, i}) \cdot \mu_{\text{role}}$$

#### Methodological Governance Rule:
- Both the competition tier multipliers ($1.00 / 0.95 / 0.85$) and the shrinkage parameter ($k_p = 5.0$) are formally designated as **experimental candidates**, NOT empirically optimal or immutable constants.
- During Phase 5 validation, the shrinkage parameter must be rigorously tested across the grid:
  $$k_p \in \{3.0, 5.0, 8.0, 10.0\}$$
- **Evaluation Criteria**:
  - If $k_p = 3.0$: Tests lighter shrinkage (greater trust in small-sample emerging breakouts).
  - If $k_p = 5.0$: Master Plan default (at 5 matches, weight = 50%; at 15 matches, weight = 75%; at 40 matches, weight = 89%).
  - If $k_p = 8.0$ or $10.0$: Heavy shrinkage (prioritizes high-volume franchise veterans).

---

### 5. Clear Separation Between Primary Rankings and Supplementary Discovery

To eliminate any residual risk of competition distortion:
1. **Primary Rankings (Top 10 Batters & Top 10 Bowlers)**:
   - Evaluated on the primary population of 826 matches (IPL and T20Is).
   - Emerging tournament data is included for players with multi-tier careers using the verified tier multipliers.
2. **Dedicated Supplementary Emerging Talent Intelligence Report (Deliverable D)**:
   - A standalone report and ranking dedicated exclusively to identifying breakthrough talents from the Men's T20 Emerging Teams Asia Cup 2024 and Asia Cup Rising Stars 2025.
   - Highlights cross-tournament consistency for players participating in both emerging tournaments without forcing them into an uncalibrated comparison against senior IPL superstars.

**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL PRIOR TO PHASE 4 IMPLEMENTATION.**
