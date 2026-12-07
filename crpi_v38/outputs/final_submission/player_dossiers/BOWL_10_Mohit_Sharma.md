# CRPI v3.8 — Player Evidence Dossier
## #10 Bowling Point Estimate: Mohit Sharma

**Discipline:** Bowling  
**Assigned Tactical Role:** Death Specialist  
**Model C Point Rank:** #10 (CRPI Score: **56.67**)  
**Model D Sensitivity Rank:** #10 (CRPI Score: 56.67)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **19.3%** (Median Rank: **#26.0**, 90% CI: **[4.0, 98.0]**)  

---

### 1. Executive Assessment
Mohit Sharma ranks **#10** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 56.67$). Evaluated across 24 independent pressure matches (292 legal balls, 289 direct impact deliveries), Mohit Sharma exhibits an impact rate of +26.56 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +1.05 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.11` (Raw Impact Rate: `+26.56 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.03` (Role-Adjusted Delta Econ (runs per over): `+1.05`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.33` (Match MAD: `75.15`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.11) + 0.20(+1.03) - 0.20(+0.33) = 0.8056$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{24}{24 + 5.0} = 0.828$$
  $$CRPI_{shrunk} = 0.828 \times 0.8056 = 0.6667$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.6667, 0, 100) = \mathbf{56.67}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 24 matches
- **High-Pressure Legal Deliveries:** 292 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 289 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 423 runs
- **High-Pressure Wickets Taken:** 28 wickets
- **High-Pressure Economy Rate:** 8.69 RPO
- **High-Pressure Bowling Average:** 15.11 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 419.0 runs (8.61 exp RPO)
- **Actual Runs Conceded:** 423 runs (8.69 act RPO)
- **Situational Expected Wickets:** 19.74 wickets
- **Actual Wickets Taken:** 28 wickets
- **Net Situational Runs Prevented ($NRP$):** **+76.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 9.96 RPO (339 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 9.96 RPO ($k = 15.0$, Role Base: 9.26 RPO)
- **High-Pressure Crisis Economy:** 8.69 RPO
- **Raw Crisis Delta Economy:** +1.27 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.23 RPO
- **Role-Adjusted Resilience Metric:** **+1.05 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 75.15 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.33
- **Consistency Assessment:** Higher match-to-match variance than population median; economy varies significantly across match contexts.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 292 legal balls across 24 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (292 >= 120) and 10 matches (24 >= 10).
- **Shrinkage Factor Applied:** 0.828 (Regresses raw score toward role population mean by 17.2%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#10**
- **Bootstrap Median Rank:** **#26.0**
- **Rank Displacement (Median - Point):** +16.0 positions
- **90% Confidence Interval:** **[4.0, 98.0]** (Width: 94.0 ranks)
- **95% Confidence Interval:** **[4.0, 98.0]**
- **Top-10 Retention Probability:** **19.3%** (193 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 292 balls (100.0%)
- **International T20I (Tier 0.95):** 0 balls (0.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **56.67** vs Model D Score = **56.67** (Difference: +0.00).

---

### 10. Strongest Supporting Evidence
1. Delivered +76.7 net runs prevented below situational baseline across 24 pressure matches.
2. High-pressure economy of 8.69 vs situational role expectation of 9.26 (Resilience: +1.05 RPO).
3. Achieved Impact Rate of +26.56 runs prevented per 100 direct impact deliveries (Z = +1.11).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [4.0, 98.0] with median rank #26.0.
2. Top-10 retention probability under 1,000 resamples is 19.3%.
3. Competition exposure: 292 IPL balls (100%), 0 T20I balls (0%).
4. Extreme death-phase volatility; median rank drops to #26.0 with only 19.3% Top-10 retention under match resampling.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Death specialist volatility: 19.3% retention, median rank 26.0, [4, 98] CI.
