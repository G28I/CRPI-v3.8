# CRPI v3.8 — Player Evidence Dossier
## #01 Bowling Point Estimate: Sai Kishore

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #1 (CRPI Score: **61.91**)  
**Model D Sensitivity Rank:** #1 (CRPI Score: 61.67)  
**Reliability Classification:** **SAMPLE-SENSITIVE**  
**Bootstrap Top-10 Retention:** **75.9%** (Median Rank: **#4.0**, 90% CI: **[1.0, 145.0]**)  

---

### 1. Executive Assessment
Sai Kishore ranks **#1** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 61.91$). Evaluated across 13 independent pressure matches (166 legal balls, 162 direct impact deliveries), Sai Kishore exhibits an impact rate of +58.31 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +2.71 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Sample-Sensitive**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.80` (Raw Impact Rate: `+58.31 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.39` (Role-Adjusted Delta Econ (runs per over): `+2.71`)
  - **Standardized Repeatability ($Z_{mad}$):** `-1.47` (Match MAD: `17.74`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.80) + 0.20(+1.39) - 0.20(-1.47) = 1.6491$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{13}{13 + 5.0} = 0.722$$
  $$CRPI_{shrunk} = 0.722 \times 1.6491 = 1.1910$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 1.1910, 0, 100) = \mathbf{61.91}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 13 matches
- **High-Pressure Legal Deliveries:** 166 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 162 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 192 runs
- **High-Pressure Wickets Taken:** 16 wickets
- **High-Pressure Economy Rate:** 6.94 RPO
- **High-Pressure Bowling Average:** 12.00 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 222.4 runs (8.04 exp RPO)
- **Actual Runs Conceded:** 192 runs (6.94 act RPO)
- **Situational Expected Wickets:** 9.24 wickets
- **Actual Wickets Taken:** 16 wickets
- **Net Situational Runs Prevented ($NRP$):** **+94.5 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 9.93 RPO (55 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 9.93 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 6.94 RPO
- **Raw Crisis Delta Economy:** +2.99 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+2.71 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 17.74 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -1.47
- **Consistency Assessment:** Significantly more consistent than population median (exceptional match predictability).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 166 legal balls across 13 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (166 >= 120) and 10 matches (13 >= 10).
- **Shrinkage Factor Applied:** 0.722 (Regresses raw score toward role population mean by 27.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#1**
- **Bootstrap Median Rank:** **#4.0**
- **Rank Displacement (Median - Point):** +3.0 positions
- **90% Confidence Interval:** **[1.0, 145.0]** (Width: 144.0 ranks)
- **95% Confidence Interval:** **[1.0, 145.0]**
- **Top-10 Retention Probability:** **75.9%** (759 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 144 balls (86.7%)
- **International T20I (Tier 0.95):** 0 balls (0.0%)
- **Emerging Leagues (Tier 0.85):** 22 balls (13.3%)
- **Model Sensitivity:** Model C Score = **61.91** vs Model D Score = **61.67** (Difference: +0.24).

---

### 10. Strongest Supporting Evidence
1. Delivered +94.5 net runs prevented below situational baseline across 13 pressure matches.
2. High-pressure economy of 6.94 vs situational role expectation of 8.14 (Resilience: +2.71 RPO).
3. Achieved Impact Rate of +58.31 runs prevented per 100 direct impact deliveries (Z = +1.80).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 145.0] with median rank #4.0.
2. Top-10 retention probability under 1,000 resamples is 75.9%.
3. Competition exposure: 144 IPL balls (87%), 0 T20I balls (0%).
4. Small sample tail: Only 13 pressure matches (166 balls); 90% rank interval extends down to #145.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **SAMPLE-SENSITIVE**
- **Strategic Recommendation:** 75.9% retention and median 4.0, but wide [1, 145] CI and only 13 matches (166 balls).
