# CRPI v3.8 — Primary Match Eligibility Policy
## Evaluation of Primary Ranking Population vs. Supplementary Analysis & 41-Match Supplementary Census

**Document ID:** CRPI-GOV-AME-01  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Reference:** `CRPI v3.8 — Final Master Plan` (Sections 5.4, 8.1, 17)  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Governing Policy for Primary Rankings)**  

---

### 1. Executive Summary & Policy Adjudication

The `CRPI v3.8 — Final Master Plan` contained an ambiguity regarding match eligibility across three separate sections:
- **Section 5.4**: Excludes matches where either innings was scheduled for fewer than 18 overs, or matches using DLS/revised targets.
- **Section 8.1**: Mentions that shortened-innings phase allocations are utilized only if the match is included in *supplementary analysis*.
- **Section 17**: States unequivocally that *"DLS and shortened matches are excluded from primary analysis."*

This document provides the definitive empirical audit, comparative evaluation, and match-level census reconciling these statements. We evaluated two candidate policies across the entire 883-match dataset (867 matches with delivery records, $N = 200,999$ rows spanning 2022–2026):
1. **Policy A (Strict Primary Population)**: Standard scheduled 20-over matches ($s_1 = 120.0, s_2 = 120.0$) with no DLS, no revised targets, and fully completed match states. All shortened, DLS-revised, and abandoned fixtures are relegated to supplementary analysis.
2. **Policy B (18-Over Threshold Population)**: Standard 20-over matches plus scheduled 18-over and 19-over matches without DLS.

#### Definitive Technical Recommendation:
**Policy A is recommended for Project-Owner Approval as the Primary Ranking Policy.**  
The empirical difference between Policy A and Policy B is exactly **3 matches**, all 3 of which are **abandoned / no-result fixtures** (Matches 15410, 39985, and 41975) that contain only 195 total deliveries and **0 additional unique batters or bowlers**. Adopting Policy A ensures zero look-ahead bias, zero match-state distortion, and 100% adherence to Section 17 of the Master Plan, while retaining 100% of the player population (881 batters, 640 bowlers).

---

### 2. Population Census Under Policy A

An exhaustive empirical census was executed across `matches.csv` ($N = 883$) and `ball_by_ball.csv` ($N = 200,999$ rows across 867 matches).

#### Table 1: Population Reconciliation

| Cohort | Match Count | Delivery Count | Unique Batters | Unique Bowlers | Analytical Treatment |
|---|:---:|:---:|:---:|:---:|---|
| **Primary Ranking Population (Policy A)** | **826** | **195,248** | **881** | **640** | Governs official Top 10 Batters & Top 10 Bowlers rankings |
| **Supplementary Match Population** | **41** | **5,751** | 358 *(all in primary)* | 269 *(all in primary)* | Retained for talent discovery, case studies & stress testing |
| **Zero-Delivery Fixtures (Abandoned Pre-Toss)** | **16** | **0** | 0 | 0 | Excluded (no delivery records exist) |
| **Total Project Dataset** | **883** | **200,999** | **881** | **640** | **100% of raw data accounted for** |

---

### 3. Exhaustive Match-Level Census of Supplementary Fixtures ($N = 41$)

The following table documents every single one of the 41 matches with delivery data excluded from the primary rankings and allocated to the Supplementary Analytical Dataset:

#### Table 2: Complete Census of Supplementary Matches

| Match ID | Competition Name | Season | Scheduled Overs ($s_1 / s_2$) | DLS? | Official Match Result | Deliveries | Formal Exclusion Reason | Classification |
|:---:|---|:---:|:---:|:---:|---|:---:|---|:---:|
| **13612** | Sri Lanka in Australia T20I Series 2022 | 2022 | 20 / 19 | Yes | Australia Won by 20 runs (D/L method) | 242 | DLS revised target; Reduced scheduled overs (20ov / 19ov) | Supplementary |
| **15410** | South Africa in India T20I Series 2022 | 2022 | 19 / 19 | No | Match Abandoned | 22 | Reduced scheduled overs (19ov / 19ov); Incomplete / Abandoned | Supplementary |
| **15546** | Bangladesh in West Indies T20I Series 2022 | 2022 | 14 / 14 | No | No Result | 82 | Reduced scheduled overs (14ov / 14ov); Incomplete / Abandoned | Supplementary |
| **15795** | India in Ireland T20I Series 2022 | 2022 | 12 / 12 | No | India Won by 7 Wickets | 139 | Reduced scheduled overs (12ov / 12ov) | Supplementary |
| **16753** | Afghanistan in Ireland T20I Series 2022 | 2022 | 11 / 11 | No | Afghanistan Won by 27 Runs | 138 | Reduced scheduled overs (11ov / 11ov) | Supplementary |
| **16754** | Afghanistan in Ireland T20I Series 2022 | 2022 | 15 / 7 | Yes | Ireland Won by 7 Wickets(D/L Method) | 134 | DLS revised target; Reduced scheduled overs (15ov / 7ov) | Supplementary |
| **17395** | Australia in India T20I Series 2022 | 2022 | 8 / 8 | Yes | India Won by 6 Wickets | 97 | DLS revised target; Reduced scheduled overs (8ov / 8ov) | Supplementary |
| **17765** | England in Australia T20I Series 2022 | 2022 | 12 / 12 | Yes | No Result | 100 | DLS revised target; Reduced scheduled overs (12ov / 12ov); Incomplete / Abandoned | Supplementary |
| **19959** | West Indies in South Africa T20I Series 2023 | 2023 | 11 / 11 | No | West Indies won by 3 wickets | 140 | Reduced scheduled overs (11ov / 11ov) | Supplementary |
| **20182** | IPL 2023 | 2023 | 20 / 20 | Yes | Punjab Kings Won by 7 Runs(D/L Method) | 222 | DLS revised target | Supplementary |
| **21070** | Ireland in Bangladesh T20I Series 2023 | 2023 | 20 / 8 | Yes | Bangladesh Won by 22 Runs (DLS method) | 174 | DLS revised target; Reduced scheduled overs (20ov / 8ov) | Supplementary |
| **21071** | Ireland in Bangladesh T20I Series 2023 | 2023 | 17 / 17 | Yes | Bangladesh Won by 77 Runs | 213 | DLS revised target; Reduced scheduled overs (17ov / 17ov) | Supplementary |
| **21586** | IPL 2023 | 2023 | 20 / 15 | Yes | Chennai Super Kings Won by 5 wickets (DLS method) | 216 | DLS revised target; Reduced scheduled overs (20ov / 15ov) | Supplementary |
| **23674** | Afghanistan in Bangladesh T20I Series 2023 | 2023 | 17 / 17 | Yes | Bangladesh Won by 6 Wickets(D/L Method) | 211 | DLS revised target; Reduced scheduled overs (17ov / 17ov) | Supplementary |
| **24822** | India in Ireland T20I Series 2023 | 2023 | 20 / 20 | Yes | India Won by 2 Runs (DLS method) | 170 | DLS revised target | Supplementary |
| **28046** | India in South Africa T20I Series 2023 | 2023 | 20 / 15 | Yes | South Africa won by 5 wickets (DLS) | 209 | DLS revised target; Reduced scheduled overs (20ov / 15ov) | Supplementary |
| **28334** | Bangladesh in New Zealand T20I Series 2023 | 2023 | 20 / 20 | Yes | New Zealand won by 17runs (DLS Method) | 218 | DLS revised target | Supplementary |
| **29984** | Australia in New Zealand T20I Series 2024 | 2024 | 20 / 10 | Yes | Australia Won by 27 Runs (DLS method) | 129 | DLS revised target; Reduced scheduled overs (20ov / 10ov) | Supplementary |
| **31278** | IPL 2024 | 2024 | 16 / 16 | No | Kolkata Knight Riders Won by 18 runs | 201 | Reduced scheduled overs (16ov / 16ov) | Supplementary |
| **31707** | New Zealand in Pakistan T20I Series 2024 | 2024 | 5 / 5 | No | No Result | 2 | Reduced scheduled overs (5ov / 5ov); Incomplete / Abandoned | Supplementary |
| **34428** | India in Sri Lanka T20I Series 2024 | 2024 | 20 / 8 | Yes | India Won by 7 wickets(D/L Method) | 168 | DLS revised target; Reduced scheduled overs (20ov / 8ov) | Supplementary |
| **36098** | South Africa in West Indies T20I Series 2024 | 2024 | 13 / 13 | Yes | West Indies Won by 8 wickets (DLS) | 141 | DLS revised target; Reduced scheduled overs (13ov / 13ov) | Supplementary |
| **36208** | South Africa in England T20I Series 2025 | 2025 | 9 / 5 | Yes | South Africa Won by 14 runs(DLS method) | 80 | DLS revised target; Reduced scheduled overs (9ov / 5ov) | Supplementary |
| **37354** | Pakistan in Australia T20I Series 2024 | 2024 | 7 / 7 | Yes | Australia Won by 29 runs | 86 | DLS revised target; Reduced scheduled overs (7ov / 7ov) | Supplementary |
| **39809** | Pakistan in New Zealand T20I Series 2025 | 2025 | 15 / 15 | Yes | New Zealand Won by 5 wickets | 176 | DLS revised target; Reduced scheduled overs (15ov / 15ov) | Supplementary |
| **39983** | Ireland in Zimbabwe T20I Series 2025 | 2025 | 9 / 9 | No | No Result | 56 | Reduced scheduled overs (9ov / 9ov); Incomplete / Abandoned | Supplementary |
| **39985** | Ireland in Zimbabwe T20I Series 2025 | 2025 | 18 / 18 | No | No Result | 113 | Reduced scheduled overs (18ov / 18ov); Incomplete / Abandoned | Supplementary |
| **40727** | IPL 2025 | 2025 | 14 / 14 | Yes | Punjab Kings Won by 5 wickets | 160 | DLS revised target; Reduced scheduled overs (14ov / 14ov) | Supplementary |
| **40749** | IPL 2025 | 2025 | 20 / 19 | Yes | Gujarat Titans Won by 3 wickets (DLS Method) | 244 | DLS revised target; Reduced scheduled overs (20ov / 19ov) | Supplementary |
| **41851** | West Indies in South Africa T20I Series 2026 | 2026 | 10 / 10 | Yes | West Indies Won by 6 runs(DLS Method) | 121 | DLS revised target; Reduced scheduled overs (10ov / 10ov) | Supplementary |
| **41975** | India in Australia T20I Series 2025 | 2025 | 18 / 18 | No | No Result | 60 | Reduced scheduled overs (18ov / 18ov); Incomplete / Abandoned | Supplementary |
| **46311** | Australia in New Zealand T20I Series 2025 | 2025 | 9 / 9 | No | No Result | 13 | Reduced scheduled overs (9ov / 9ov); Incomplete / Abandoned | Supplementary |
| **46749** | England in New Zealand T20I Series 2025 | 2025 | 14 / 14 | No | No Result | 25 | Reduced scheduled overs (14ov / 14ov); Incomplete / Abandoned | Supplementary |
| **48514** | Pakistan in Sri Lanka T20I Series 2026 | 2026 | 12 / 12 | No | Sri Lanka Won by 14 runs | 157 | Reduced scheduled overs (12ov / 12ov) | Supplementary |
| **48610** | England in Sri Lanka T20I Series 2026 | 2026 | 17 / 15 | Yes | England Won by 11 runs (DLS method) | 194 | DLS revised target; Reduced scheduled overs (17ov / 15ov) | Supplementary |
| **48611** | England in Sri Lanka T20I Series 2026 | 2026 | 20 / 17 | Yes | England Won by 6 wickets(DLS Method) | 233 | DLS revised target; Reduced scheduled overs (20ov / 17ov) | Supplementary |
| **50137** | IPL 2026 | 2026 | 11 / 11 | Yes | Rajasthan Royals Won by 27 runs | 144 | DLS revised target; Reduced scheduled overs (11ov / 11ov) | Supplementary |
| **50190** | New Zealand in Bangladesh T20I Series 2026 | 2026 | 15 / 15 | Yes | New Zealand Won by 6 wickets (DLS Method) | 161 | DLS revised target; Reduced scheduled overs (15ov / 15ov) | Supplementary |
| **50371** | IPL 2026 | 2026 | 19 / 19 | Yes | Lucknow Super Giants Won by 9 runs (DLS method) | 241 | DLS revised target; Reduced scheduled overs (19ov / 19ov) | Supplementary |
| **50408** | West Indies in India T20I Series 2026 | 2026 | 9 / 9 | No | No Result | 55 | Reduced scheduled overs (9ov / 9ov); Incomplete / Abandoned | Supplementary |
| **54711** | India in Japan T20I Match 2026 | 2026 | 5 / 5 | Yes | India Won by 2 runs | 64 | DLS revised target; Reduced scheduled overs (5ov / 5ov) | Supplementary |

---

### 4. Zero-Delivery Fixtures (Abandoned Pre-Toss) ($N = 16$)

The remaining 16 matches in `matches.csv` contain zero deliveries in `ball_by_ball.csv` due to pre-match weather abandonments:
Matches **15414, 21544, 21584, 30126, 30177, 30179, 31280, 31652, 31697, 31709, 35508, 37305, 37340, 40733, 40755, 42080**.
All 16 are formally logged in `exclusion_ledger.csv`.

**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL PRIOR TO PHASE 3.**
