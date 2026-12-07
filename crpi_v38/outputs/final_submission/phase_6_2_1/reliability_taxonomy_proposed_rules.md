# CRPI v3.8 — Reliability Taxonomy Governance & Classification Hierarchy Specification
**Document Reference:** `crpi_v38/outputs/final_submission/phase_6_2_1/reliability_taxonomy_proposed_rules.md`  
**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1)  
**Governance Scope:** Independent Statistical Governance & Shortlist Classification  
**Status:** Formal Audit & Proposed Decision Framework (Awaiting Project-Owner Acceptance)

---

## 1. Executive Summary & Purpose

The purpose of this specification is to resolve documented inconsistencies in the **Reliability Taxonomy** published in Phase 6.1 and Phase 6.2, and to establish a deterministic, mathematically exhaustive, and mutually exclusive classification hierarchy.

In Phase 6.2, the taxonomy definition for **Strong Shortlist Evidence** explicitly specified three joint criteria:
1. Top-10 Bootstrap Retention Probability $\ge 60.0\%$.
2. 90% Rank Confidence Interval Width $\le 50.0$ ranks.
3. Independent Pressure Match Count $\ge 25$ matches.

However, the published candidate dossier for **Naman Dhir** classified him as **Strong Shortlist Evidence** despite him having only **22 independent pressure matches** (234 high-pressure deliveries faced). This constitutes a direct violation of the published criteria. 

This document:
- Formally documents the conflict for all candidates in the Output B shortlists.
- Decouples the four distinct statistical dimensions commonly conflated under "reliability".
- Presents the **Existing-Rule Outcome** (where rules are enforced strictly without exception).
- Proposes a revised, deterministic classification hierarchy marked **[PROPOSED FOR PROJECT-OWNER APPROVAL]**.
- Prohibits verbal generalizations such as calling a player the "most reliable player in the population" based solely on bootstrap retention.

---

## 2. Decoupling the Four Orthogonal Dimensions of Player Reliability

A primary finding of the Phase 6.2.1 mathematical audit is that previous deliverables conflated four distinct, mathematically independent properties:

```
+---------------------------------------------------------------------------------------------------+
|                                 FOUR DIMENSIONS OF STATISTICAL PROFILE                             |
+---------------------------------------------------------------------------------------------------+
| 1. Point-Estimate Performance: Historical observed rate under pressure (CRPI score / rank)         |
| 2. Bootstrap Retention Probability: Empirical probability P(Rank <= 10) under match resampling     |
| 3. Parameter Uncertainty / Rank Interval Width: Dispersion of rank distribution (CI_90 width)     |
| 4. Sample Exposure Depth: Volume of independent opportunities (N_matches, N_balls)                |
+---------------------------------------------------------------------------------------------------+
```

### 2.1 Why These Properties Diverge
- **High Retention $\ne$ High Match Volume**: A player can have a 76.9% retention probability with only 16 matches (e.g., Matthew Wade) because their historical point estimate is so extreme that they stay in the Top 10 across many resamples, even though their rank interval has a catastrophic tail ([1.0, 127.0]).
- **Narrow Interval Width $\ne$ High Retention**: A player with 55 matches can have a very narrow confidence interval (e.g., [20.0, 35.0], width = 15), but 0% Top-10 retention because their true performance is solidly anchored outside the Top 10.
- **Bootstrap Stability $\ne$ Future Predictive Reliability**: High bootstrap retention merely confirms that the historical ranking is stable against which specific matches are sampled from the 2022–2024 dataset. It provides zero guarantee of future predictive performance in 2025/2026.

### 2.2 Corrected Language Mandate
- **Banned Language**: "Player X is the most reliable player in the population."
- **Mandated Language**: "Player X exhibits the highest Top-10 retention probability (85.0%) under 1,000-replicate match-level block bootstrap resampling within the observed 826-match primary population."

---

## 3. Audit of Output B Candidates Under Existing Published Rules

Evaluating all 20 shortlisted candidates in Output B against the strict published Phase 6.2 rules:
- **Strong Shortlist Evidence**: Retention $\ge 60\%$, $CI_{90}\text{ width} \le 50$, Matches $\ge 25$.
- **Moderate Shortlist Evidence**: Retention $\ge 30\%$, $CI_{90}\text{ width} \le 60$, Matches $\ge 20$ (and does not meet Strong).
- **Sample-Sensitive**: Retention $\ge 30\%$, but Matches $< 20$ OR $CI_{90}\text{ width} \ge 80$.
- **Fragile Point Estimate**: Retention $< 30\%$, OR Median Rank $> 20$ with wide tail.

### Table 3.1: Output B Batting Criteria Audit

| Player Name | Point Rank | Retention % | CI 90 Width | Matches | Criteria Evaluation | Published Tier | Implied Tier (Strict Rules) | Audit Status |
|---|:---:|:---:|:---:|:---:|---|---|---|:---:|
| Matthew Wade | #1 | 76.9% | 126.00 | 16 | Width > 80, Matches < 20 | Sample-Sensitive | Sample-Sensitive | **ALIGNED** |
| Tim David | #2 | 38.9% | 62.00 | 46 | Ret [30-60), Matches $\ge 25$ | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| **Naman Dhir** | **#3** | **69.4%** | **36.05** | **22** | **Fails Matches $\ge 25$** | **Strong Shortlist** | **Moderate Shortlist** | **CONFLICT** |
| Tilak Varma | #4 | 48.5% | 30.00 | 52 | Ret [30-60), Matches $\ge 25$ | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| Tristan Stubbs | #5 | 32.3% | 56.00 | 42 | Ret [30-60), Matches $\ge 25$ | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| Shashank Singh | #6 | 38.9% | 60.00 | 30 | Ret [30-60), Matches $\ge 25$ | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| Suryakumar Yadav | #7 | 16.0% | 59.05 | 44 | Ret < 30%, Median 23.0 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |
| Ashutosh Sharma | #8 | 12.8% | 86.05 | 25 | Ret < 30%, Width > 80 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |
| Andre Russell | #9 | 21.4% | 93.00 | 42 | Ret < 30%, Width > 80 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |
| David Miller | #10 | 14.7% | 67.05 | 55 | Ret < 30%, Median 26.0 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |

### Table 3.2: Output B Bowling Criteria Audit

| Player Name | Point Rank | Retention % | CI 90 Width | Matches | Criteria Evaluation | Published Tier | Implied Tier (Strict Rules) | Audit Status |
|---|:---:|:---:|:---:|:---:|---|---|---|:---:|
| Sai Kishore | #1 | 75.9% | 144.00 | 13 | Width > 80, Matches < 20 | Sample-Sensitive | Sample-Sensitive | **ALIGNED** |
| Akeal Hosein | #2 | 66.9% | 31.00 | 33 | Ret $\ge 60\%$, Width $\le 50$, M $\ge 25$ | Strong Shortlist | Strong Shortlist | **ALIGNED** |
| Abrar Ahmed | #3 | 85.0% | 16.00 | 26 | Ret $\ge 60\%$, Width $\le 50$, M $\ge 25$ | Strong Shortlist | Strong Shortlist | **ALIGNED** |
| Sunil Narine | #4 | 62.7% | 21.00 | 34 | Ret $\ge 60\%$, Width $\le 50$, M $\ge 25$ | Strong Shortlist | Strong Shortlist | **ALIGNED** |
| Mohammad Nawaz | #5 | 52.7% | 55.00 | 23 | Ret [30-60), Matches [20-25) | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| Sufiyan Muqeem | #6 | 51.4% | 105.20 | 16 | Width > 80, Matches < 20 | Sample-Sensitive | Sample-Sensitive | **ALIGNED** |
| Mahedi Hasan | #7 | 30.6% | 46.00 | 25 | Ret [30-60), Matches $\ge 25$ | Moderate Shortlist | Moderate Shortlist | **ALIGNED** |
| Kagiso Rabada | #8 | 4.4% | 96.00 | 42 | Ret < 30%, Median 45.0 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |
| **Jamie Overton** | **#9** | **46.8%** | **53.05** | **18** | **Matches < 20 (has 18)** | **Moderate Shortlist** | **Sample-Sensitive** | **CONFLICT** |
| Mohit Sharma | #10 | 19.3% | 94.00 | 24 | Ret < 30%, Width > 80 | Fragile Point Estimate | Fragile Point Estimate | **ALIGNED** |

---

## 4. Proposed Mutually Exclusive Hierarchy [PROPOSED FOR PROJECT-OWNER APPROVAL]

To eliminate classification gaps and ambiguity, we specify two governance options for project-owner selection:

### Option A: Authoritative Strict Enforcement (Status Quo)
Under Option A, the published Phase 6.2 rule is enforced strictly without ad-hoc waivers:
- **Naman Dhir** is classified as **Moderate Shortlist Evidence** (due to having 22 matches, failing $M \ge 25$).
- **Jamie Overton** is classified as **Sample-Sensitive** (due to having 18 matches, failing $M \ge 20$).
- Output B Batting has **0 candidates** in Strong Shortlist Evidence (all 10 batters fall into Moderate Evidence, Sample-Sensitive, or Fragile Estimate).
- Output B Bowling has **3 candidates** in Strong Shortlist Evidence (Abrar Ahmed, Sunil Narine, Akeal Hosein).

### Option B: Calibrated Delivery-Volume Rule [RECOMMENDED PROPOSAL]
Option B recognizes that high-pressure match counts naturally differ between top-order batters (who face high volume in fewer crisis matches) and death specialists. It introduces an exposure equivalence rule:
$$\text{Eligible for Strong Evidence if: } \text{Retention} \ge 60.0\% \text{ AND } CI_{\text{width}} \le 50.0 \text{ AND } (N_{\text{matches}} \ge 25 \text{ OR } [N_{\text{matches}} \ge 20 \text{ AND } N_{\text{balls}} \ge 200])$$

Under Option B:
- **Naman Dhir** qualifies for **Strong Shortlist Evidence** because he has 22 matches ($> 20$) and 234 high-pressure balls ($> 200$).
- **Jamie Overton** has 18 matches ($< 20$), so he remains in **Sample-Sensitive** or requires a specific bowler exposure threshold.

### Formal Mathematical Pseudo-Code for Option B:

```python
def classify_candidate_reliability(retention_pct, ci_width, matches, balls):
    # Tier 4: Fragile Point Estimate (Low retention)
    if retention_pct < 30.0:
        return "Fragile Point Estimate"
    
    # Tier 3: Sample-Sensitive (Extreme tail risk or sparse opportunity)
    if matches < 20 or ci_width >= 80.0:
        return "Sample-Sensitive"
    
    # Tier 1: Strong Shortlist Evidence (High retention, compact interval, verified sample)
    if (retention_pct >= 60.0) and (ci_width <= 50.0):
        if (matches >= 25) or (matches >= 20 and balls >= 200):
            return "Strong Shortlist Evidence"
    
    # Tier 2: Moderate Shortlist Evidence (Default for stable candidates)
    return "Moderate Shortlist Evidence"
```

---

## 5. Formal Recommendation & Sign-Off Request

Until explicit project-owner authorization is granted for Option B:
1. **The authoritative release documents must report Option A (Strict Rule Outcome)** in all formal verification tables, explicitly noting that Naman Dhir achieves 69.4% retention and a [1.0, 37.1] interval but falls into Moderate Evidence under the locked 25-match threshold.
2. In the narrative dossiers, Naman Dhir's exceptional conditional retention (69.4%) and delivery volume (234 balls) must be highlighted alongside his 22-match limitation.
3. Option B is formally submitted to the Project Owner as an approved governance decision item.
