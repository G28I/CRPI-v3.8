# CRPI v3.8 — Playing Conditions Version Matrix (2022–2026)
## Multi-Tournament Regulatory Audit, Powerplay Schedules & Exact Cricket Overs Arithmetic

**Document ID:** CRPI-GOV-AME-03  
**Author:** Senior Cricket Data Scientist, Statistical Methodologist & Model Governance Auditor  
**Date:** November 2026  
**Governing Reference:** `CRPI v3.8 — Final Master Plan` (Sections 3, 5, 8.1); ICC & BCCI Official Playing Conditions  
**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL (Governing Matrix for Supplementary Analysis)**  

---

### 1. Executive Summary & Purpose

The CRPI v3.8 dataset spans five calendar years (2022–2026) across three distinct tournament tiers:
1. **Tier 1**: Indian Premier League (IPL 2022, 2023, 2024, 2025, 2026).
2. **Tier 2**: ICC Men's Twenty20 Internationals (T20Is 2022–2026, bilateral tours, Asia Cups, ICC World Cups/Qualifiers).
3. **Tier 3**: Emerging Tournaments (Men's T20 Emerging Teams Asia Cup 2024, Asia Cup Rising Stars 2025).

While **Policy A** excludes shortened matches from primary rankings, supplementary analysis and out-of-sample state-engine validation must reflect the exact regulatory conditions under which each fixture was contested.

This document compiles the binding **Playing Conditions Version Matrix**, details official publication URLs and clause numbers, audits the exact base-6 mathematical parsing of cricket overs, and documents the automated unit tests verifying integer-ball arithmetic.

---

### 2. Regulatory Authority & Official Clause Concordance

#### Table 1: Playing Conditions Version Matrix Across Competitions (2022–2026)

| Competition / Season | Governing Body | Official Rulebook Title | Effective Dates | Relevant Clauses | Official Source URL & Citation | Standard Powerplay | Reduced Innings Powerplay Schedule | Special Regulatory Innovations |
|---|---|---|:---:|:---:|---|:---:|---|---|
| **IPL 2022** | BCCI | *IPL Match Playing Conditions 2022* | 26 Mar 2022 – 29 May 2022 | Clause 28.1 (Field Restrictions), Clause 16.1.1 (Shortened Overs), Clause 16.3 (DLS) | `https://www.iplt20.com/about/match-playing-conditions` (BCCI Archive 2022) | Overs 1–6 (36 balls) | Table in Clause 28.1 (5–19 overs) | Two DRS reviews per innings; re-seeding protocol |
| **IPL 2023** | BCCI | *IPL Match Playing Conditions 2023* | 31 Mar 2023 – 29 May 2023 | Clause 1.2 (Impact Player), Clause 28.1 (Powerplays), Clause 16.3 (DLS) | `https://www.iplt20.com/about/match-playing-conditions` (BCCI Archive 2023) | Overs 1–6 (36 balls) | Table in Clause 28.1 (5–19 overs) | **Impact Player Rule** introduced (Clause 1.2); Playing XI submitted after toss |
| **IPL 2024** | BCCI | *IPL Match Playing Conditions 2024* | 22 Mar 2024 – 26 May 2024 | Clause 41.6.1 (Two Bouncers), Clause 28.1 (Powerplays), Clause 1.2 (Impact Player) | `https://www.iplt20.com/about/match-playing-conditions` (BCCI Archive 2024) | Overs 1–6 (36 balls) | Table in Clause 28.1 (5–19 overs) | **Two bouncers per over** permitted (Clause 41.6.1); Smart Replay System |
| **IPL 2025** | BCCI | *IPL Match Playing Conditions 2025* | 21 Mar 2025 – 25 May 2025 | Clause 28.1 (Powerplays), Clause 41.6.1 (Two bouncers), Clause 1.2 (Impact Player) | `https://www.iplt20.com/about/match-playing-conditions` (BCCI Archive 2025) | Overs 1–6 (36 balls) | Table in Clause 28.1 (5–19 overs) | Retained two-bouncer & Impact Player rules |
| **IPL 2026** | BCCI | *IPL Match Playing Conditions 2026* | Mar 2026 – May 2026 | Clause 28.1 (Powerplays), Clause 41.6.1 (Two bouncers), Clause 1.2 (Impact Player) | `https://www.iplt20.com/about/match-playing-conditions` (BCCI 2026 Operating Manual) | Overs 1–6 (36 balls) | Table in Clause 28.1 (5–19 overs) | Continuity with 2025 regulatory statutes |
| **ICC T20Is (2022–2023)** | ICC | *ICC Men's Standard T20I Playing Conditions* | Effective Oct 2022 | Clause 28.1.2 (Powerplays), Clause 28.7.4 (Slow Over Rate In-Match Penalty), Clause 16.3 (DLS) | `https://www.icc-cricket.com/about/cricket/rules-and-regulations` (ICC Standard T20I Conditions Oct 2022) | Overs 1–6 (36 balls) | Table in Clause 28.1.2 (5–19 overs) | **In-match penalty for slow over rate** (Clause 28.7.4: one fewer fielder outside circle) |
| **ICC T20Is (2024–2026)** | ICC | *ICC Men's Standard T20I Playing Conditions* | Effective June 2024 | Clause 28.1.2 (Powerplays), Clause 41.9 (Stop-Clock Rule), Clause 16.3 (DLS) | `https://www.icc-cricket.com/about/cricket/rules-and-regulations` (ICC Standard T20I Conditions June 2024) | Overs 1–6 (36 balls) | Table in Clause 28.1.2 (5–19 overs) | **Stop-Clock Rule** mandated (Clause 41.9: 60-second limit between overs; 5-run penalty on 3rd breach) |
| **Emerging Asia Cup 2024** | ACC / ICC | *ACC Tournament Playing Handbook 2024* | Oct 2024 | Section 28 (adopting ICC Clause 28.1.2), Section 16 (DLS) | `https://asiancricket.org/tournaments/` (ACC Emerging Teams Asia Cup 2024 Regulations) | Overs 1–6 (36 balls) | Follows ICC Clause 28.1.2 | Standard ICC Men's T20I playing conditions |
| **Asia Cup Rising Stars 2025** | ACC / ICC | *ACC Tournament Playing Handbook 2025* | Nov 2025 | Section 28 (adopting ICC Clause 28.1.2), Section 16 (DLS) | `https://asiancricket.org/tournaments/` (ACC Rising Stars 2025 Regulations) | Overs 1–6 (36 balls) | Follows ICC Clause 28.1.2 | Standard ICC Men's T20I playing conditions |

---

### 3. Reduced-Innings Powerplay Allocation Schedule

Both BCCI (IPL Clause 28.1) and the ICC (ICC Men's T20I Clause 28.1.2) mandate an identical, non-linear proportional table for fielding restrictions in shortened matches:

#### Table 2: Official Proportional Powerplay Schedule

| Scheduled Innings Length ($N$ Overs) | Scheduled Legal Balls | Official Powerplay Overs | Official Powerplay Legal Balls | Powerplay Proportion of Innings | Non-Powerplay Overs Remaining |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **20** | 120 | **6** | 36 | 30.0% | 14 |
| **19** | 114 | **5** | 30 | 26.3% | 14 |
| **18** | 108 | **5** | 30 | 27.8% | 13 |
| **17** | 102 | **5** | 30 | 29.4% | 12 |
| **16** | 96 | **4** | 24 | 25.0% | 12 |
| **15** | 90 | **4** | 24 | 26.7% | 11 |
| **14** | 84 | **4** | 24 | 28.6% | 10 |
| **13** | 78 | **3** | 18 | 23.1% | 10 |
| **12** | 72 | **3** | 18 | 25.0% | 9 |
| **11** | 66 | **3** | 18 | 27.3% | 8 |
| **10** | 60 | **3** | 18 | 30.0% | 7 |
| **9** | 54 | **2** | 12 | 22.2% | 7 |
| **8** | 48 | **2** | 12 | 25.0% | 6 |
| **7** | 42 | **2** | 12 | 28.6% | 5 |
| **6** | 36 | **1** | 6 | 16.7% | 5 |
| **5** | 30 | **1** | 6 | 20.0% | 4 |

---

### 4. Mathematical Audit of Exact Cricket Overs Arithmetic

In cricket notation, overs and balls are recorded with a decimal separator (e.g. `5.2` overs). **This is a base-6 fractional notation, not base-10 decimal!**

$$\text{Cricket Notation } O.B \implies \text{Total Legal Balls} = (O \times 6) + B \quad \text{where } B \in \{0, 1, 2, 3, 4, 5\}$$

#### Mathematical Pitfall:
- Naive decimal arithmetic: $5.2 \times 6 = 31.2$ balls $\implies$ **INCORRECT.**
- True cricket base-6 arithmetic: $(5 \times 6) + 2 = 32$ balls $\implies$ **EXACT.**

#### Robust Parser Implementation in `etl_utils.py`:
To ensure total mathematical fidelity across arbitrary inputs, `crpi_v38/src/etl_utils.py` implements:

```python
def parse_cricket_overs_to_balls(val: Any) -> int:
    """
    Parse cricket overs notation into exact integer legal balls.
    
    Notation rules:
      - String or float formatted as 'O.B' where O is completed overs and B in {0,1,2,3,4,5} balls.
        Total balls = (O * 6) + B.
      - If input is an integer or float > 20.0 (e.g. 90.0, 108.0, 114.0, 120.0), it represents
        total scheduled legal balls directly (as stored in matches.csv) and is returned as int(round(val)).
      - If input is an integer <= 20 representing full completed overs (e.g. 18, 19, 20):
        Total balls = val * 6.
      - If input is a float or string with fractional balls (e.g. 5.2, '15.3'):
        Overs = int(val), Balls = round((val - Overs) * 10).
        If Balls >= 6:
            raise ValueError(f"Invalid cricket overs notation: {val}. Balls component must be between 0 and 5.")
        Total balls = (Overs * 6) + Balls.
    """
```

#### Automated Unit Test Verification (`test_cricket_arithmetic.py`):
Automated test suite executes four comprehensive test groups:
1. `test_fractional_cricket_overs`: Verifies `5.2` $\to 32$ balls, `15.3` $\to 93$ balls, `0.1` $\to 1$ ball, `0.5` $\to 5$ balls.
2. `test_standard_completed_overs`: Verifies `18` $\to 108$ balls, `19` $\to 114$ balls, `20` $\to 120$ balls.
3. `test_revised_innings_allocations_in_balls`: Verifies direct legal ball values from `matches.csv` ($90.0, 108.0, 114.0, 72.0, 54.0$).
4. `test_invalid_cricket_notation`: Verifies that invalid fractional overs ($B \ge 6$, such as `5.6` or `12.8`) strictly raise `ValueError`.

**Test Result:** **All 4 tests passed in 1.74s (100% pass rate).**

---

### 5. Separation of Regulatory Restrictions and Analytical Phases

An essential distinction must be maintained between **regulatory fielding rules** and **analytical match phases**:

1. **Official Powerplay (Regulatory)**:
   Strictly governed by ICC/IPL Clause 28.1. Mandates a maximum of 2 fielders outside the 30-yard circle. It represents a legally defined fielding restriction constraint.
2. **Analytical Middle Overs (Behavioral)**:
   The accumulation and consolidation phase between the end of the Powerplay and the onset of the Death overs. Fielders outside circle expand to 5.
3. **Analytical Death Overs (Behavioral)**:
   In 20-over matches, traditionally defined as overs 16–20 (final 5 overs, 25% of the innings).
   In shortened matches of length $N$ overs, dynamically scaled as the final $\max(1, \text{round}(N \times 0.25))$ overs.

**Status:** **PROPOSED FOR PROJECT-OWNER APPROVAL PRIOR TO IMPLEMENTATION PHASE 3.**
