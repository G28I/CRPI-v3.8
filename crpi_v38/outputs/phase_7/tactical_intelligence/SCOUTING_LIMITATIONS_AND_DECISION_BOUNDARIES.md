# SCOUTING_LIMITATIONS_AND_DECISION_BOUNDARIES.md — Governance Guardrails on Tactical Use

**Stage:** Phase 7.7 — Responsible Tactical & Analytical Boundaries

---

## 1. Explicit Limits of Inference

1. **Zero Opponent-Quality / Lineup Strength Normalization Inside Player Impact:**
   CRPI baselines control for competition tier, innings, phase, and wicket/run-rate resource state (`k=30`), **not** batter-vs-bowler strength (elo/quality of individual opponent faced). A high-pressure impact score inflated in associate-heavy T20I bilaterals or Emerging fixtures (`Phase 7.5`) cannot automatically be equated to IPL death-over opposition.
2. **Adversity Intensity (`Q >= 70`) $\ne$ Outcome Leverage (`WP` Swing):**
   As proven in Phase 7.4, CRPI measures execution under high deficit/collapse burden (`mean RRR = 18.75`, `5.17` wickets lost), not exclusively balanced 50/50 finishes (`Spearman rho = -0.27` vs single-ball WP leverage in Innings 2). Tactical deployment must inspect score-context splits (`Inn1 vs Inn2`) before equating CRPI to game-winning chase finishing alone.
3. **Sub-Split Sample Variance:**
   Contextual splits (`vs Spin`, `vs LHB`, `Inn1/Inn2`) partition a player's already finite high-pressure sample (`~150–600` balls). Splits below `15` balls are suppressed (`NaN`), and any split between `15–50` balls (e.g., Matthew Wade `33` HP balls vs spin) carries wide sampling error and must be corroborated with all-pressure (`Q < 70` + `Q >= 70`) video/scouting evidence.
4. **Zero Financial / Acquisition Prescription:**
   CRPI is strictly a **cricket performance & reliability intelligence tool**. It excludes age curves, injury availability, fielding, leadership, salary cap allocation, squad retention slots, and team balance constraints, and never outputs valuation or bidding targets.
