# CRPI v3.8 — Player Evidence Dossier
## #08 Bowling Point Estimate: Kagiso Rabada

**Discipline:** Bowling  
**Assigned Tactical Role:** Powerplay Specialist  
**Model C Point Rank:** #8 (CRPI Score: **57.74**)  
**Model D Sensitivity Rank:** #7 (CRPI Score: 57.65)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **4.4%** (Median Rank: **#45.0**, 90% CI: **[11.0, 107.0]**)  

---

### 1. Executive Assessment
Kagiso Rabada ranks **#8** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 57.74$). Evaluated across 42 independent pressure matches (350 legal balls, 343 direct impact deliveries), Kagiso Rabada exhibits an impact rate of +4.58 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +1.16 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+0.93` (Raw Impact Rate: `+4.58 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.38` (Role-Adjusted Delta Econ (runs per over): `+1.16`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.16` (Match MAD: `74.91`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+0.93) + 0.20(+1.38) - 0.20(-0.16) = 0.8662$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{42}{42 + 5.0} = 0.894$$
  $$CRPI_{shrunk} = 0.894 \times 0.8662 = 0.7741$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.7741, 0, 100) = \mathbf{57.74}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 42 matches
- **High-Pressure Legal Deliveries:** 350 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 343 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 514 runs
- **High-Pressure Wickets Taken:** 26 wickets
- **High-Pressure Economy Rate:** 8.81 RPO
- **High-Pressure Bowling Average:** 19.77 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 489.8 runs (8.40 exp RPO)
- **Actual Runs Conceded:** 514 runs (8.81 act RPO)
- **Situational Expected Wickets:** 21.50 wickets
- **Actual Wickets Taken:** 26 wickets
- **Net Situational Runs Prevented ($NRP$):** **+15.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 8.66 RPO (471 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 8.66 RPO ($k = 15.0$, Role Base: 7.78 RPO)
- **High-Pressure Crisis Economy:** 8.81 RPO
- **Raw Crisis Delta Economy:** -0.15 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** -1.31 RPO
- **Role-Adjusted Resilience Metric:** **+1.16 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 74.91 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.16
- **Consistency Assessment:** Significantly more consistent than population median (exceptional match predictability).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 350 legal balls across 42 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (350 >= 120) and 10 matches (42 >= 10).
- **Shrinkage Factor Applied:** 0.894 (Regresses raw score toward role population mean by 10.6%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#8**
- **Bootstrap Median Rank:** **#45.0**
- **Rank Displacement (Median - Point):** +37.0 positions
- **90% Confidence Interval:** **[11.0, 107.0]** (Width: 96.0 ranks)
- **95% Confidence Interval:** **[11.0, 107.0]**
- **Top-10 Retention Probability:** **4.4%** (44 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 267 balls (76.3%)
- **International T20I (Tier 0.95):** 83 balls (23.7%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **57.74** vs Model D Score = **57.65** (Difference: +0.09).

---

### 10. Strongest Supporting Evidence
1. Delivered +15.7 net runs prevented below situational baseline across 42 pressure matches.
2. High-pressure economy of 8.81 vs situational role expectation of 7.78 (Resilience: +1.16 RPO).
3. Achieved Impact Rate of +4.58 runs prevented per 100 direct impact deliveries (Z = +0.93).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [11.0, 107.0] with median rank #45.0.
2. Top-10 retention probability under 1,000 resamples is 4.4%.
3. Competition exposure: 267 IPL balls (76%), 83 T20I balls (24%).
4. Severe phase mismatch: Career PP specialist benchmarked against PP low pressure (~7.2 RPO) while 85% of crisis balls occurred in Death/Middle overs. Median rank is #45.0.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Phase mismatch artifact: 4.4% retention, median rank 45.0, [11, 107] CI.
