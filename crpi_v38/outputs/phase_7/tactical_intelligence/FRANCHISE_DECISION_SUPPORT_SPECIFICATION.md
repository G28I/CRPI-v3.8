# FRANCHISE_DECISION_SUPPORT_SPECIFICATION.md — Reliability-Gated Franchise Decision Framework

**Stage:** Phase 7.7 / Stage 1 Closure — Franchise Cricket Intelligence & Decision-Support Architecture  
**Script:** `crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py`  
**Backing Data:** [PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv](PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv), [RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv](RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv), [CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv](../../bootstrap/CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv)

---

## 1. Shift From Point-Rank Tables to Multi-Dimensional Shortlist Evidence

Raw rank lists (`#1..#10`) collapse three distinct tactical dimensions into a single scalar:
1. **Point Performance (`CRPI Model C`):** Historical shrinkage-adjusted pressure execution score (`kp=5.0`).
2. **Sample & Bootstrap Stability:** Unconditional Top-10 retention (`P(Top 10 across N=1000)`), 90% rank interval bounds, and median rank. **Current shortlist ordering uses Phase 7.3 Dynamic-Role Baseline-Aware (`DR-BA`) bootstrap estimates as the primary uncertainty source**, while **Historical Phase 6.2.3 Fixed-Role (`P6.2.3`)** estimates and historical reliability tiers (`historical_p6_fixed_role_reliability_tier`) are preserved strictly as labelled comparison metrics. Reliability thresholds are not redefined for `DR-BA` (`dynamic_reliability_classification = NOT_DEFINED_HISTORICAL_P6_TIER_ONLY`).
3. **Contextual Tactical Archetype:** Observable ball-by-ball deployment across game phase (`PP / Middle / Death`), innings context (`Setting Inn1 vs Chasing Inn2`), and opponent matchup (`vs Pace / vs Spin` batting; `vs RHB / vs LHB` bowling).

---

## 2. Operational Franchise Shortlist Categories (Phase 7.3 DR-BA Primary vs Historical P6.2.3 Fixed-Role)

| Operational Category | Operational Decision Role | Representative Candidates: `DR-BA` Unconditional Retention (`90% Rank CI`) vs Historical `P6.2.3` Fixed-Role (`Tier`) |
|---|---|---|
| **Anchored Core Elites (High `DR-BA` Retention or Large-Sample `>= 40m`)** | Low uncertainty of genuine high-volume pressure execution | **Bowlers:** Abrar Ahmed (`DR-BA 68.9%`, `[1, 25]` \| `P6.2.3 73.5%`, `[1, 21]`, High), Akeal Hosein (`DR-BA 66.6%`, `[1, 30]` \| `P6.2.3 67.7%`, `[1, 32]`, High), Sunil Narine (`DR-BA 46.9%`, `[3, 34]` \| `P6.2.3 50.4%`, `[3, 28]`, High). **Batters:** Namboori Tilak Varma (`DR-BA 44.1%`, `52m`, `[2, 40]` \| `P6.2.3 48.9%`, `[2, 37]`, Moderate), Tim David (`DR-BA 36.5%`, `46m`, `[2, 62]` \| `P6.2.3 41.7%`, `[2, 57]`, Moderate). |
| **Gate-Volatile / Boundary-Sensitive Leaders** | Dominant rate efficiency with `13–16` HP matches near the `10m / 120b` eligibility cutoff (`DR-BA 6.3% / 24.6%`; `P6.2.3 7.2% / 19.4%` gate failure) | **Matthew Wade** (`DR-BA 76.9%`, `16m`, `[1, 22]` cond. \| `P6.2.3 76.1%`, `[1, 127]`, High), **Sai Kishore** (`DR-BA 62.8%`, `13m`, `[1, 17]` cond. \| `P6.2.3 74.4%`, `[1, 145]`, High). |
| **Moderate / Role-Sensitive Specialist Tier** | Strong tactical fit requiring phase/matchup deployment awareness and role-boundary monitoring | **Batters:** Naman Dhir (`DR-BA 56.0%`, `[1, 42]` \| `P6.2.3 50.4%`, `[1, 54]`), Shashank Singh (`DR-BA 30.6%`, `[1, 70]` \| `P6.2.3 41.4%`, `[1, 54]`), Tristan Stubbs (`DR-BA 27.9%`, `[3, 69]`, `38.6%` switch \| `P6.2.3 33.3%`, `[3, 54]`), Andre Russell (`DR-BA 21.2%`, `[4, 85]` \| `P6.2.3 22.3%`, `[3, 88]`), Suryakumar Yadav (`DR-BA 17.1%`, `[5, 80]` \| `P6.2.3 23.1%`, `[3, 70]`). **Bowlers:** Sufiyan Muqeem (`DR-BA 49.4%`, `[1, 85]` \| `P6.2.3 47.0%`, `[1, 108]`), Mahedi Hasan (`DR-BA 39.1%`, `[3, 48]` \| `P6.2.3 33.1%`, `[3, 49]`), Jamie Overton (`DR-BA 39.1%`, `[2, 57]`, `22.2%` switch \| `P6.2.3 37.8%`, `[3, 65]`), Mohammad Nawaz (`DR-BA 38.5%`, `[2, 64]` \| `P6.2.3 44.7%`, `[2, 65]`), Mohit Sharma (`DR-BA 25.9%`, `[2, 102]` \| `P6.2.3 35.3%`, `[2, 92]`). |
| **Hidden Stability Movers & Role-Boundary Drops** | Candidates whose `DR-BA` shortlist rank diverges sharply from point rank | **Movers Up:** Towhid Hridoy (`Point #33`, `DR-BA 31.2%`, `[2, 104]` \| `P6.2.3 23.9%`, `[2, 131]`), Kuldeep Yadav (`Point #11`, `54m`, `DR-BA 19.9%`, `[4, 63]` \| `P6.2.3 26.1%`, `[3, 63]`). **Role-Boundary Drop:** Kagiso Rabada (`Point #8`, `P6.2.3 23.2%` -> `FR-BA 20.7%` -> `DR-BA 5.5%`, `[10, 110]`, `55.9%` role-switch frequency). |
