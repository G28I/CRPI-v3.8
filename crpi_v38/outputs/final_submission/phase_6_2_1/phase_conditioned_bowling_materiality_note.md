# CRPI v3.8 — Materiality Technical Note: Phase-Conditioned Bowling Sensitivity Audit
**Document Reference:** `crpi_v38/outputs/final_submission/phase_6_2_1/phase_conditioned_bowling_materiality_note.md`  
**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Governing Authorization:** Primary Model C Lock ($k_p = 5.0$, uniform $m_{\text{tier}} \equiv 1.00$)  
**Scope:** Independent Statistical Sensitivity Analysis across all 141 Qualified Bowlers

---

## 1. Executive Summary & Statement of Materiality

Under strict governance instructions, **Model C remains the official, locked primary ranking model** for SupeRR Selector Season 2. However, independent statistical auditing demonstrates that bowling evaluations exhibit **material sensitivity** when baseline economy rates are conditioned on delivery match phase (Powerplay overs 1–6, Middle overs 7–15, Death overs 16–20) rather than player-level tactical role classifications alone.

This sensitivity is **material, not negligible**:
- **Kyle Jamieson** rises from **#14 to #5** (+9 ranks, entering the Top 10).
- **Jamie Overton** surges from **#9 to #4** (+5 ranks).
- **Sunil Narine** drops from **#4 to #8** (-4 ranks).
- **Kagiso Rabada** shifts from **#8 to #10** (-2 ranks).
- **Mohit Sharma** drops from **#10 to #11** (-1 rank, displaced from the Top 10).

Because these shifts alter candidate composition and ordering in the elite tier, the primary bowling Top 10 cannot be presented as an invariant, phase-neutral ranking. Both models are mathematically valid, but answer **related, non-identical evaluative questions**.

---

## 2. Side-by-Side Primary vs. Phase-Matched Top 10 Comparison

The following table presents the official primary Model C ranking alongside the phase-matched alternative for all affected Top-10 positions. All values are directly traceable to `crpi_v38/outputs/final_submission/phase_6_2/phase_conditioned_bowling_sensitivity.csv`.

| Primary Rank | Player Name | Assigned Role | Primary Score | Phase-Matched Rank | Phase-Matched Score | Rank Displacement | Movement Status |
|:---:|---|---|:---:|:---:|:---:|:---:|---|
| **#1** | **Sai Kishore** | Middle Specialist | **61.91** | **#1** | **63.73** | **0** | **Invariant Leader**: Elite control across both frameworks (+58.31 impact). |
| **#2** | **Akeal Hosein** | Multi-Phase | **60.53** | **#3** | **60.46** | -1 | **Stable Core**: Multi-phase versatility minimizes phase distortion. |
| **#3** | **Abrar Ahmed** | Middle Specialist | **60.28** | **#2** | **60.91** | +1 | **Stable Core**: Middle overs choking profile remains invariant. |
| **#4** | **Sunil Narine** | Middle Specialist | **59.25** | **#8** | **57.53** | **-4** | **Material Shift**: High middle-overs baseline dilutes delta resilience. |
| **#5** | **Mohammad Nawaz** | Middle Specialist | **58.78** | **#6** | **58.43** | -1 | **Stable Contributor**: Minor rank adjustment. |
| **#6** | **Sufiyan Muqeem** | Middle Specialist | **58.54** | **#7** | **58.32** | -1 | **Stable Contributor**: High raw impact preserves standing. |
| **#7** | **Mahedi Hasan** | Multi-Phase | **57.83** | **#9** | **57.16** | -2 | **Stable Contributor**: Multi-phase distribution dampens shift. |
| **#8** | **Kagiso Rabada** | Powerplay Specialist | **57.74** | **#10** | **56.47** | **-2** | **Phase Dilution**: Retains Top-10 standing (#10), but compressed score. |
| **#9** | **Jamie Overton** | Middle Specialist | **57.54** | **#4** | **58.91** | **+5** | **Material Gainer**: Middle-overs resilience recognized at true phase difficulty. |
| **#10** | **Mohit Sharma** | Death Specialist | **56.67** | **#11** | **56.46** | **-1** | **Displaced from Top 10**: Edged out by Jamieson's surge (-0.01 pt margin). |
| *#14* | *Kyle Jamieson* | *Multi-Phase* | *55.71* | **#5** | **58.84** | **+9** | **Enters Top 10**: High-difficulty crisis overs reweighted appropriately. |

---

## 3. Structural Root Cause: Role Classification vs. Crisis Delivery Phase

Why do the Primary Model C and the Phase-Conditioned Model diverge?

### 3.1 The Role-Based Baseline Mechanism (Primary Model C)
In primary Model C, a bowler's baseline resilience is determined by comparing their high-pressure economy rate to a **smoothed role-specific benchmark**:
- **Death Specialists**: benchmarked against non-high-pressure balls with $Q < 70$.
- **Powerplay, Middle, and Multi-Phase Specialists**: benchmarked against ordinary low-pressure balls with $Q < 30$.

This assumes a bowler's tactical deployment is homogeneous across both low-pressure and high-pressure situations.

### 3.2 The Tactical Crisis Phase Shift
In practice, franchise captains alter bowler deployment under crisis:
1. **The Middle Specialist Death Tax**: Bowlers classified as "Middle Specialists" (e.g., Jamie Overton, Mohit Sharma) are frequently thrust into death overs during extreme high-pressure matches. Under primary Model C, their death-overs performance is evaluated against an ordinary low-pressure middle-overs baseline ($\sim 8.14$ RPO), artificially penalizing them for death-overs run rates that would be considered excellent in context.
2. **The Powerplay Specialist Crisis Distortion**: Bowlers classified as "Powerplay Specialists" (e.g., Kagiso Rabada) bowl primarily in overs 1–6 during routine matches, but bowl 42% of their crisis deliveries in overs 16–20 under high pressure. When evaluated against a Powerplay baseline ($\sim 7.78$ RPO), their crisis economy rate appears inflated, whereas phase-matching benchmarks their death overs against expected death-overs economy ($\sim 10.2$ RPO).

---

## 4. Analytical Interpretation: Related, Non-Identical Questions

It is critical for decision-makers to recognize that these two models evaluate performance through distinct conceptual lenses:

```
+---------------------------------------------------------------------------------------------------+
| MODEL C (PRIMARY): "HOW MUCH VALUE DOES THE BOWLER ADD RELATIVE TO THEIR DESIGNATED TACTICAL ROLE?" |
| - Evaluates whether a bowler outperforms peer specialists assigned the same nominal responsibility.|
| - Preserves role integrity across the full 826-match population.                                  |
| - Locked official baseline for Rajasthan Royals SupeRR Selector Season 2.                         |
+---------------------------------------------------------------------------------------------------+
| PHASE-MATCHED (SENSITIVITY): "HOW MUCH VALUE DOES THE BOWLER ADD RELATIVE TO THE EXACT OVERS BOWLED?" |
| - Evaluates delivery-by-delivery execution conditioned on situational phase difficulty.           |
| - Eliminates deployment bias when captains misallocate specialists across tactical phases.        |
| - Identifies latent death-overs resilience obscured by nominal middle-overs classification.       |
+---------------------------------------------------------------------------------------------------+
```

### Governance Clarification on Kagiso Rabada:
Under strict auditing standards, **Rabada's shift to #10 in the phase-matched ranking is NOT a "correction" of an error in the primary ranking**. It is an alternative estimate under a different model formulation. Because Model C is locked by Project-Owner directive, Rabada remains officially ranked at **#8 ($CRPI = 57.74$)**. His phase-matched rank (#10, $CRPI = 56.47$) is disclosed exclusively as a robustness sensitivity.

---

## 5. Candidate Movements: Entering and Leaving the Top 10

### 5.1 Kyle Jamieson: #14 to #5 (+9 Displacement)
Kyle Jamieson faced substantial crisis volume across middle and death overs. In Model C, his baseline was diluted across general multi-phase distributions, yielding $CRPI = 55.71$ (#14). Under phase matching, his elite middle-overs containment is decoupled from death-overs containment, revealing a phase-matched resilience score of $+3.12$ RPO and lifting him to #5 ($CRPI = 58.84$).

### 5.2 Jamie Overton: #9 to #4 (+5 Displacement)
Overton bowled significant death overs under high pressure despite his "Middle Specialist" tag. Phase-matching removes the penalty of conceding death-overs runs against a middle-overs baseline, driving his phase-matched score to $58.91$ (#4).

### 5.3 Sunil Narine: #4 to #8 (-4 Displacement)
Narine is an all-time elite middle-overs control bowler. Because his routine baseline economy is already historically low ($\sim 6.2$ RPO), his delta resilience under high pressure is smaller when benchmarked strictly against overs 7–15 peers, causing a modest downward displacement from #4 to #8.

### 5.4 Mohit Sharma: #10 to #11 (-1 Displacement)
Mohit Sharma bowls exclusively death overs in crisis ($Q \ge 70$). His primary Model C score of $56.67$ (#10) is displaced to #11 ($56.46$) purely due to Kyle Jamieson jumping into #5, by a razor-thin margin of 0.008 points behind Kagiso Rabada (#10, 56.47).

---

## 6. Audit Traceability & Population Completeness

All 141 qualified bowlers in the primary population are tracked in:
`crpi_v38/outputs/final_submission/phase_6_2/phase_conditioned_bowling_sensitivity.csv`

Every score, delta resilience, and rank displacement has been verified against the underlying delivery parquet. Reviewers are directed to that dataset for delivery-level inspection.
