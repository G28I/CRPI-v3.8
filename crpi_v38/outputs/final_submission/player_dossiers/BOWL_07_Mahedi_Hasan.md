# CRPI v3.8 — Player Evidence Dossier
## #07 Bowling Point Estimate: Mahedi Hasan

**Discipline:** Bowling  
**Assigned Tactical Role:** Multi-Phase  
**Model C Point Rank:** #7 (CRPI Score: **57.83**)  
**Model D Sensitivity Rank:** #8 (CRPI Score: 57.44)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **30.6%** (Median Rank: **#16.0**, 90% CI: **[4.0, 50.0]**)  

---

### 1. Executive Assessment
Mahedi Hasan ranks **#7** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 57.83$). Evaluated across 25 independent pressure matches (233 legal balls, 230 direct impact deliveries), Mahedi Hasan exhibits an impact rate of +22.42 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +1.93 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+0.84` (Raw Impact Rate: `+22.42 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.08` (Role-Adjusted Delta Econ (runs per over): `+1.93`)
  - **Standardized Repeatability ($Z_{mad}$):** `-1.09` (Match MAD: `43.02`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+0.84) + 0.20(+1.08) - 0.20(-1.09) = 0.9402$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{25}{25 + 5.0} = 0.833$$
  $$CRPI_{shrunk} = 0.833 \times 0.9402 = 0.7835$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.7835, 0, 100) = \mathbf{57.83}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 25 matches
- **High-Pressure Legal Deliveries:** 233 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 230 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 235 runs
- **High-Pressure Wickets Taken:** 13 wickets
- **High-Pressure Economy Rate:** 6.05 RPO
- **High-Pressure Bowling Average:** 18.08 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 274.1 runs (7.06 exp RPO)
- **Actual Runs Conceded:** 235 runs (6.05 act RPO)
- **Situational Expected Wickets:** 11.59 wickets
- **Actual Wickets Taken:** 13 wickets
- **Net Situational Runs Prevented ($NRP$):** **+51.6 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 7.65 RPO (229 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 7.65 RPO ($k = 15.0$, Role Base: 8.25 RPO)
- **High-Pressure Crisis Economy:** 6.05 RPO
- **Raw Crisis Delta Economy:** +1.60 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** -0.33 RPO
- **Role-Adjusted Resilience Metric:** **+1.93 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 43.02 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -1.09
- **Consistency Assessment:** Significantly more consistent than population median (exceptional match predictability).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 233 legal balls across 25 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (233 >= 120) and 10 matches (25 >= 10).
- **Shrinkage Factor Applied:** 0.833 (Regresses raw score toward role population mean by 16.7%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#7**
- **Bootstrap Median Rank:** **#16.0**
- **Rank Displacement (Median - Point):** +9.0 positions
- **90% Confidence Interval:** **[4.0, 50.0]** (Width: 46.0 ranks)
- **95% Confidence Interval:** **[4.0, 50.0]**
- **Top-10 Retention Probability:** **30.6%** (306 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 0 balls (0.0%)
- **International T20I (Tier 0.95):** 233 balls (100.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **57.83** vs Model D Score = **57.44** (Difference: +0.39).

---

### 10. Strongest Supporting Evidence
1. Delivered +51.6 net runs prevented below situational baseline across 25 pressure matches.
2. High-pressure economy of 6.05 vs situational role expectation of 8.25 (Resilience: +1.93 RPO).
3. Achieved Impact Rate of +22.42 runs prevented per 100 direct impact deliveries (Z = +0.84).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [4.0, 50.0] with median rank #16.0.
2. Top-10 retention probability under 1,000 resamples is 30.6%.
3. Competition exposure: 0 IPL balls (0%), 233 T20I balls (100%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Proven contributor (30.6% retention, median 16.0, [2, 50] CI).
