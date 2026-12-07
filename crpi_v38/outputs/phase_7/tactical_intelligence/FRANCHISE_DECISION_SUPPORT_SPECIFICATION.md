# FRANCHISE_DECISION_SUPPORT_SPECIFICATION.md — Reliability-Gated Franchise Decision Framework

**Stage:** Phase 7.7 — Franchise Cricket Intelligence & Decision-Support Architecture  
**Script:** `crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py`  
**Backing Data:** [PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/tactical_intelligence/PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv), [RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/tactical_intelligence/RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv)

---

## 1. Shift From Point-Rank Tables to Multi-Dimensional Shortlist Evidence

Raw rank lists (`#1..#10`) collapse three distinct tactical dimensions into a single scalar:
1. **Point Performance (`CRPI Model C`):** Historical shrinkage-adjusted pressure execution score (`kp=5.0`).
2. **Sample & Bootstrap Stability:** Unconditional Top-10 retention (`P(Top 10 across N=1000)`), 90% rank interval bounds, and median rank (`Phase 6.2.3 & Phase 7.3`).
3. **Contextual Tactical Archetype:** Observable ball-by-ball deployment across game phase (`PP / Middle / Death`), innings context (`Setting Inn1 vs Chasing Inn2`), and opponent matchup (`vs Pace / vs Spin` batting; `vs RHB / vs LHB` bowling).

---

## 2. Operational Franchise Shortlist Categories (Reliability-Aware Ordering)

| Tier / Designation | Operational Decision Role | Representative Candidates (Unconditional Top-10 Retention, 90% Rank CI) |
|---|---|---|
| **Anchored Core Elites (`High Reliability >= 50%` or Robust Large-Sample `>= 40m`)** | Low uncertainty of genuine high-volume pressure execution | **Bowlers:** Abrar Ahmed (`73.5%`, `[1, 21]`), Akeal Hosein (`67.7%`, `[1, 32]`), Sunil Narine (`50.4%`, `[3, 28]`). **Batters:** Namboori Tilak Varma (`48.9%`, `52m`, `[2, 37]`), Tim David (`41.7%`, `46m`, `[2, 57]`). |
| **Gate-Volatile / Boundary-Sensitive Leaders (`High Retention, Wide Rank Tail`)** | Dominant rate efficiency with `13–16` HP matches near the `10m / 120b` eligibility cutoff | **Matthew Wade** (`76.1%`, `16m`, `[1, 127]` — misses cutoff in `72/1000` replicates), **Sai Kishore** (`74.4%`, `13m`, `[1, 145]` — misses cutoff in `194/1000` replicates). |
| **Moderate / Sample-Sensitive Specialist Tier (`20%–49%` Unconditional)** | Strong role tactical fit requiring phase/matchup deployment awareness | **Batters:** Naman Dhir (`50.4%`, `[1, 54]`), Shashank Singh (`41.4%`, `[1, 54]`), Tristan Stubbs (`33.3%`, `[3, 54]`), Suryakumar Yadav (`23.1%`, `[3, 70]`), Andre Russell (`22.3%`, `[3, 88]`). **Bowlers:** Sufiyan Muqeem (`47.0%`, `[1, 108]`), Mohammad Nawaz (`44.7%`, `[2, 65]`), Jamie Overton (`37.8%`, `[3, 65]`), Mohit Sharma (`35.3%`, `[2, 92]`), Mahedi Hasan (`33.1%`, `[3, 49]`). |
| **Hidden Stability Movers Beyond Point Top 10** | Rank outside #10 on point estimate yet out-retain point #8/#10 in bootstrap stability | **Towhid Hridoy** (`Point #33`, `23.9%` Top-10 retention vs #8 Ashutosh Sharma `14.1%`, #10 David Miller `15.1%`); **Kuldeep Yadav** (`Point #11`, `54m`, `26.1%` retention, `[3, 63]` vs #8 Kagiso Rabada `23.2%`, `[4, 88]`). |
