# CRPI v3.8 — Player Evidence Dossier
## #04 Bowling Point Estimate: Sunil Narine

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #4 (CRPI Score: **59.25**)  
**Model D Sensitivity Rank:** #4 (CRPI Score: 59.25)  
**Reliability Classification:** **STRONG SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **62.7%** (Median Rank: **#8.0**, 90% CI: **[2.0, 23.0]**)  

---

### 1. Executive Assessment
Sunil Narine ranks **#4** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 59.25$). Evaluated across 34 independent pressure matches (448 legal balls, 439 direct impact deliveries), Sunil Narine exhibits an impact rate of +41.54 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +2.33 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Strong Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.34` (Raw Impact Rate: `+41.54 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.20` (Role-Adjusted Delta Econ (runs per over): `+2.33`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.10` (Match MAD: `58.73`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.34) + 0.20(+1.20) - 0.20(-0.10) = 1.0612$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{34}{34 + 5.0} = 0.872$$
  $$CRPI_{shrunk} = 0.872 \times 1.0612 = 0.9252$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.9252, 0, 100) = \mathbf{59.25}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 34 matches
- **High-Pressure Legal Deliveries:** 448 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 439 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 435 runs
- **High-Pressure Wickets Taken:** 29 wickets
- **High-Pressure Economy Rate:** 5.83 RPO
- **High-Pressure Bowling Average:** 15.00 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 573.2 runs (7.68 exp RPO)
- **Actual Runs Conceded:** 435 runs (5.83 act RPO)
- **Situational Expected Wickets:** 23.84 wickets
- **Actual Wickets Taken:** 29 wickets
- **Net Situational Runs Prevented ($NRP$):** **+182.4 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 8.43 RPO (276 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 8.43 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 5.83 RPO
- **Raw Crisis Delta Economy:** +2.61 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+2.33 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 58.73 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.10
- **Consistency Assessment:** Significantly more consistent than population median (exceptional match predictability).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 448 legal balls across 34 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (448 >= 120) and 10 matches (34 >= 10).
- **Shrinkage Factor Applied:** 0.872 (Regresses raw score toward role population mean by 12.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#4**
- **Bootstrap Median Rank:** **#8.0**
- **Rank Displacement (Median - Point):** +4.0 positions
- **90% Confidence Interval:** **[2.0, 23.0]** (Width: 21.0 ranks)
- **95% Confidence Interval:** **[2.0, 23.0]**
- **Top-10 Retention Probability:** **62.7%** (627 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 448 balls (100.0%)
- **International T20I (Tier 0.95):** 0 balls (0.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **59.25** vs Model D Score = **59.25** (Difference: +0.00).

---

### 10. Strongest Supporting Evidence
1. Delivered +182.4 net runs prevented below situational baseline across 34 pressure matches.
2. High-pressure economy of 5.83 vs situational role expectation of 8.14 (Resilience: +2.33 RPO).
3. Achieved Impact Rate of +41.54 runs prevented per 100 direct impact deliveries (Z = +1.34).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [2.0, 23.0] with median rank #8.0.
2. Top-10 retention probability under 1,000 resamples is 62.7%.
3. Competition exposure: 448 IPL balls (100%), 0 T20I balls (0%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **STRONG SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Elite control anchor (62.7% retention, median 8.0, [1, 23] CI).
