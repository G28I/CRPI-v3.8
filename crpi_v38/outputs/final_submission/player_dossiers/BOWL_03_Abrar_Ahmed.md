# CRPI v3.8 — Player Evidence Dossier
## #03 Bowling Point Estimate: Abrar Ahmed

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #3 (CRPI Score: **60.28**)  
**Model D Sensitivity Rank:** #3 (CRPI Score: 59.77)  
**Reliability Classification:** **STRONG SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **85.0%** (Median Rank: **#5.0**, 90% CI: **[1.0, 17.0]**)  

---

### 1. Executive Assessment
Abrar Ahmed ranks **#3** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 60.28$). Evaluated across 26 independent pressure matches (308 legal balls, 302 direct impact deliveries), Abrar Ahmed exhibits an impact rate of +61.03 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +2.17 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Strong Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.87` (Raw Impact Rate: `+61.03 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.12` (Role-Adjusted Delta Econ (runs per over): `+2.17`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.61` (Match MAD: `80.06`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.87) + 0.20(+1.12) - 0.20(+0.61) = 1.2259$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{26}{26 + 5.0} = 0.839$$
  $$CRPI_{shrunk} = 0.839 \times 1.2259 = 1.0282$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 1.0282, 0, 100) = \mathbf{60.28}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 26 matches
- **High-Pressure Legal Deliveries:** 308 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 302 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 257 runs
- **High-Pressure Wickets Taken:** 25 wickets
- **High-Pressure Economy Rate:** 5.01 RPO
- **High-Pressure Bowling Average:** 10.28 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 371.2 runs (7.23 exp RPO)
- **Actual Runs Conceded:** 257 runs (5.01 act RPO)
- **Situational Expected Wickets:** 17.67 wickets
- **Actual Wickets Taken:** 25 wickets
- **Net Situational Runs Prevented ($NRP$):** **+184.3 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 7.46 RPO (148 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 7.46 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 5.01 RPO
- **Raw Crisis Delta Economy:** +2.45 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+2.17 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 80.06 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.61
- **Consistency Assessment:** Higher match-to-match variance than population median; economy varies significantly across match contexts.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 308 legal balls across 26 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (308 >= 120) and 10 matches (26 >= 10).
- **Shrinkage Factor Applied:** 0.839 (Regresses raw score toward role population mean by 16.1%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#3**
- **Bootstrap Median Rank:** **#5.0**
- **Rank Displacement (Median - Point):** +2.0 positions
- **90% Confidence Interval:** **[1.0, 17.0]** (Width: 16.0 ranks)
- **95% Confidence Interval:** **[1.0, 17.0]**
- **Top-10 Retention Probability:** **85.0%** (850 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 0 balls (0.0%)
- **International T20I (Tier 0.95):** 308 balls (100.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **60.28** vs Model D Score = **59.77** (Difference: +0.51).

---

### 10. Strongest Supporting Evidence
1. Delivered +184.3 net runs prevented below situational baseline across 26 pressure matches.
2. High-pressure economy of 5.01 vs situational role expectation of 8.14 (Resilience: +2.17 RPO).
3. Achieved Impact Rate of +61.03 runs prevented per 100 direct impact deliveries (Z = +1.87).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 17.0] with median rank #5.0.
2. Top-10 retention probability under 1,000 resamples is 85.0%.
3. Competition exposure: 0 IPL balls (0%), 308 T20I balls (100%).
4. Zero IPL exposure to date; 100% of volume derived from T20 International cricket.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **STRONG SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Highest bootstrap retention in population: 85.0% retention, median rank 5.0, [1, 17] CI.
