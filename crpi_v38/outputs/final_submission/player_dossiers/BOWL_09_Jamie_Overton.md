# CRPI v3.8 — Player Evidence Dossier
## #09 Bowling Point Estimate: Jamie Overton

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #9 (CRPI Score: **57.54**)  
**Model D Sensitivity Rank:** #9 (CRPI Score: 57.30)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **46.8%** (Median Rank: **#11.0**, 90% CI: **[2.0, 55.0]**)  

---

### 1. Executive Assessment
Jamie Overton ranks **#9** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 57.54$). Evaluated across 18 independent pressure matches (239 legal balls, 233 direct impact deliveries), Jamie Overton exhibits an impact rate of +27.73 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +3.99 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+0.95` (Raw Impact Rate: `+27.73 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+2.02` (Role-Adjusted Delta Econ (runs per over): `+3.99`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.07` (Match MAD: `63.93`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+0.95) + 0.20(+2.02) - 0.20(+0.07) = 0.9631$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{18}{18 + 5.0} = 0.783$$
  $$CRPI_{shrunk} = 0.783 \times 0.9631 = 0.7538$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.7538, 0, 100) = \mathbf{57.54}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 18 matches
- **High-Pressure Legal Deliveries:** 239 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 233 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 288 runs
- **High-Pressure Wickets Taken:** 20 wickets
- **High-Pressure Economy Rate:** 7.23 RPO
- **High-Pressure Bowling Average:** 14.40 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 311.9 runs (7.83 exp RPO)
- **Actual Runs Conceded:** 288 runs (7.23 act RPO)
- **Situational Expected Wickets:** 15.52 wickets
- **Actual Wickets Taken:** 20 wickets
- **Net Situational Runs Prevented ($NRP$):** **+64.6 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 11.50 RPO (60 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 11.50 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 7.23 RPO
- **Raw Crisis Delta Economy:** +4.27 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+3.99 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 63.93 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.07
- **Consistency Assessment:** Higher match-to-match variance than population median; economy varies significantly across match contexts.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 239 legal balls across 18 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (239 >= 120) and 10 matches (18 >= 10).
- **Shrinkage Factor Applied:** 0.783 (Regresses raw score toward role population mean by 21.7%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#9**
- **Bootstrap Median Rank:** **#11.0**
- **Rank Displacement (Median - Point):** +2.0 positions
- **90% Confidence Interval:** **[2.0, 55.0]** (Width: 53.0 ranks)
- **95% Confidence Interval:** **[2.0, 55.0]**
- **Top-10 Retention Probability:** **46.8%** (468 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 87 balls (36.4%)
- **International T20I (Tier 0.95):** 152 balls (63.6%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **57.54** vs Model D Score = **57.30** (Difference: +0.24).

---

### 10. Strongest Supporting Evidence
1. Delivered +64.6 net runs prevented below situational baseline across 18 pressure matches.
2. High-pressure economy of 7.23 vs situational role expectation of 8.14 (Resilience: +3.99 RPO).
3. Achieved Impact Rate of +27.73 runs prevented per 100 direct impact deliveries (Z = +0.95).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [2.0, 55.0] with median rank #11.0.
2. Top-10 retention probability under 1,000 resamples is 46.8%.
3. Competition exposure: 87 IPL balls (36%), 152 T20I balls (64%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Proven contributor (46.8% retention, median 11.0, [2, 55] CI).
