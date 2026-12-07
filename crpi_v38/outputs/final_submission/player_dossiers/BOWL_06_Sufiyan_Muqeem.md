# CRPI v3.8 — Player Evidence Dossier
## #06 Bowling Point Estimate: Sufiyan Muqeem

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #6 (CRPI Score: **58.54**)  
**Model D Sensitivity Rank:** #6 (CRPI Score: 57.84)  
**Reliability Classification:** **SAMPLE-SENSITIVE**  
**Bootstrap Top-10 Retention:** **51.4%** (Median Rank: **#10.0**, 90% CI: **[1.0, 106.2]**)  

---

### 1. Executive Assessment
Sufiyan Muqeem ranks **#6** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 58.54$). Evaluated across 16 independent pressure matches (232 legal balls, 226 direct impact deliveries), Sufiyan Muqeem exhibits an impact rate of +57.25 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +0.30 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Sample-Sensitive**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.77` (Raw Impact Rate: `+57.25 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+0.19` (Role-Adjusted Delta Econ (runs per over): `+0.30`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.11` (Match MAD: `58.47`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.77) + 0.20(+0.19) - 0.20(-0.11) = 1.1212$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{16}{16 + 5.0} = 0.762$$
  $$CRPI_{shrunk} = 0.762 \times 1.1212 = 0.8542$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.8542, 0, 100) = \mathbf{58.54}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 16 matches
- **High-Pressure Legal Deliveries:** 232 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 226 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 218 runs
- **High-Pressure Wickets Taken:** 22 wickets
- **High-Pressure Economy Rate:** 5.64 RPO
- **High-Pressure Bowling Average:** 9.91 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 273.6 runs (7.08 exp RPO)
- **Actual Runs Conceded:** 218 runs (5.64 act RPO)
- **Situational Expected Wickets:** 14.23 wickets
- **Actual Wickets Taken:** 22 wickets
- **Net Situational Runs Prevented ($NRP$):** **+129.4 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 6.22 RPO (111 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 6.22 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 5.64 RPO
- **Raw Crisis Delta Economy:** +0.58 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+0.30 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 58.47 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.11
- **Consistency Assessment:** Significantly more consistent than population median (exceptional match predictability).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 232 legal balls across 16 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (232 >= 120) and 10 matches (16 >= 10).
- **Shrinkage Factor Applied:** 0.762 (Regresses raw score toward role population mean by 23.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#6**
- **Bootstrap Median Rank:** **#10.0**
- **Rank Displacement (Median - Point):** +4.0 positions
- **90% Confidence Interval:** **[1.0, 106.2]** (Width: 105.2 ranks)
- **95% Confidence Interval:** **[1.0, 106.2]**
- **Top-10 Retention Probability:** **51.4%** (514 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 0 balls (0.0%)
- **International T20I (Tier 0.95):** 156 balls (67.2%)
- **Emerging Leagues (Tier 0.85):** 76 balls (32.8%)
- **Model Sensitivity:** Model C Score = **58.54** vs Model D Score = **57.84** (Difference: +0.70).

---

### 10. Strongest Supporting Evidence
1. Delivered +129.4 net runs prevented below situational baseline across 16 pressure matches.
2. High-pressure economy of 5.64 vs situational role expectation of 8.14 (Resilience: +0.30 RPO).
3. Achieved Impact Rate of +57.25 runs prevented per 100 direct impact deliveries (Z = +1.77).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 106.2] with median rank #10.0.
2. Top-10 retention probability under 1,000 resamples is 51.4%.
3. Competition exposure: 0 IPL balls (0%), 156 T20I balls (67%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **SAMPLE-SENSITIVE**
- **Strategic Recommendation:** 51.4% retention and median 10.0, but wide [1, 106.2] CI across 16 matches.
