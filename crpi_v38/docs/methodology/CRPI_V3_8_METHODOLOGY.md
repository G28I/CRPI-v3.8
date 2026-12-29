# CRPI v3.8 — Mathematical Methodology & Model C Specification

**Authoritative Benchmark:** Model C ($k_p = 5.0$, uniform tier multiplier $m_{\text{tier}} = 1.00$, Policy A `826` standard 20-over matches, `195,210` regular deliveries, `60,219` high-pressure deliveries at $Q \ge 70.0$).

---

## 1. Delivery Accounting & Legal Denominators

- **Legal delivery indicator (`is_legal`):** Excludes `'wide'`, `'Overstep'`, and `'other'` extras.
- **Batter ball faced (`is_batter_ball_faced`):** Excludes `'wide'` only (`batter_balls_faced = 1` on no-balls and legal balls).
- **Direct bowling impact denominator:** $N_{\text{impact}} = N_{\text{legal}} - N_{\text{neutral\_extras}}$ where neutral extras are `'byes'`, `'legbyes'`, and `'Penalty'`, eliminating bye/leg-bye dilution of bowler credit.
- **Bowler chargeable runs:** `'wide' -> e1 + e2`, `'Overstep' / 'other' -> runs + e1`, neutral extras `-> 0`, regular deliveries `-> runs`.

## 2. Continuous Pressure Quantification & Hierarchical Expected Baselines

- **Innings 1 Raw Pressure:** Trailing deficit relative to tier par (`172 / 165 / 155`) using causal burn-in `expected_remaining_runs` adjusted for wicket multiplier, match progress, and resource-state collapse penalty.
- **Innings 2 Raw Pressure:** Clipped Required Run Rate to Expected Run Rate ratio (`[0.2, 5.0]`) amplified by wickets-in-hand burden $(1 + W/10)^{1.3}$ and overs-remaining compression $(120 / \max(12, R_{\text{balls}}))^{0.35}$.
- **Expanding Percentile Partition:** Deliveries scoring $\ge 70.0$ strictly relative to prior completed years (`2022` burn-in self-referenced through `2023`, causal `< y` thereafter) enter the High-Pressure pool (`60,219` deliveries, `30.85%`).
- **4-Level Empirical Bayes Baselines (`k = 30`):** Shrinking `(comp_tier, innings, phase, resource_state)` -> `(comp_tier, innings, phase)` -> `(comp_tier, phase)` -> `phase` on strictly causal prior windows.

## 3. Three-Component Role-Stratified Scoring & Shrinkage

- **Impact (`60%` weight):** Runs added (batting) or runs prevented (bowling) per 100 direct/faced deliveries under $Q \ge 70.0$, valuing each wicket at `10.0` runs (`WICKET_VALUATION_RUNS`).
- **Role-Stratified Resilience (`20%` weight):** Shift in scoring/economy between $Q \ge 70.0$ and baseline ($Q < 30.0$; $Q < 70.0$ for Finishers/Lower/Tail and Death Specialists), smoothed with $k_{\text{res}} = 15.0$ below $20$ baseline balls and centered on role peers ($\ge 30$ HP balls).
- **Match Repeatability (`-20%` weight):** Raw unscaled Median Absolute Deviation (MAD) across independent qualifying matches ($\ge 5$ batting / $\ge 6$ bowling HP balls; role median fallback if $< 3$ matches).
- **Shrinkage & Scaling:** $w = \frac{m}{m + 5.0}$, $\text{CRPI}_{\text{final}} = w \cdot \text{CRPI}_{\text{raw}} + (1 - w)\cdot \mu_{\text{role}}$, $\text{Score} = \text{clip}(50 + 10 \cdot \text{CRPI}_{\text{final}}, 0, 100)$.
- **Clean-Room Tolerance Verification (Phase 7.1):** Verified to `3.55e-14` (Batting) and `2.13e-14` (Bowling) across all `881` batters / `640` bowlers with `0` rank shifts.
