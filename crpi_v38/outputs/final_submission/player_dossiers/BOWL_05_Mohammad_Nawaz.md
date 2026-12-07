# CRPI v3.8 — Player Evidence Dossier
## #05 Bowling Point Estimate: Mohammad Nawaz

**Discipline:** Bowling  
**Assigned Tactical Role:** Middle Specialist  
**Model C Point Rank:** #5 (CRPI Score: **58.78**)  
**Model D Sensitivity Rank:** #5 (CRPI Score: 58.34)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **52.7%** (Median Rank: **#10.0**, 90% CI: **[1.0, 56.0]**)  

---

### 1. Executive Assessment
Mohammad Nawaz ranks **#5** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 58.78$). Evaluated across 23 independent pressure matches (253 legal balls, 250 direct impact deliveries), Mohammad Nawaz exhibits an impact rate of +50.04 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +1.35 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.57` (Raw Impact Rate: `+50.04 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+0.71` (Role-Adjusted Delta Econ (runs per over): `+1.35`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.08` (Match MAD: `64.12`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.57) + 0.20(+0.71) - 0.20(+0.08) = 1.0683$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{23}{23 + 5.0} = 0.821$$
  $$CRPI_{shrunk} = 0.821 \times 1.0683 = 0.8776$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.8776, 0, 100) = \mathbf{58.78}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 23 matches
- **High-Pressure Legal Deliveries:** 253 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 250 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 249 runs
- **High-Pressure Wickets Taken:** 22 wickets
- **High-Pressure Economy Rate:** 5.91 RPO
- **High-Pressure Bowling Average:** 11.32 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 301.7 runs (7.16 exp RPO)
- **Actual Runs Conceded:** 249 runs (5.91 act RPO)
- **Situational Expected Wickets:** 14.60 wickets
- **Actual Wickets Taken:** 22 wickets
- **Net Situational Runs Prevented ($NRP$):** **+125.1 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 7.53 RPO (235 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 7.53 RPO ($k = 15.0$, Role Base: 8.14 RPO)
- **High-Pressure Crisis Economy:** 5.91 RPO
- **Raw Crisis Delta Economy:** +1.63 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** +0.28 RPO
- **Role-Adjusted Resilience Metric:** **+1.35 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 64.12 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.08
- **Consistency Assessment:** Higher match-to-match variance than population median; economy varies significantly across match contexts.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 253 legal balls across 23 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (253 >= 120) and 10 matches (23 >= 10).
- **Shrinkage Factor Applied:** 0.821 (Regresses raw score toward role population mean by 17.9%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#5**
- **Bootstrap Median Rank:** **#10.0**
- **Rank Displacement (Median - Point):** +5.0 positions
- **90% Confidence Interval:** **[1.0, 56.0]** (Width: 55.0 ranks)
- **95% Confidence Interval:** **[1.0, 56.0]**
- **Top-10 Retention Probability:** **52.7%** (527 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 0 balls (0.0%)
- **International T20I (Tier 0.95):** 253 balls (100.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **58.78** vs Model D Score = **58.34** (Difference: +0.44).

---

### 10. Strongest Supporting Evidence
1. Delivered +125.1 net runs prevented below situational baseline across 23 pressure matches.
2. High-pressure economy of 5.91 vs situational role expectation of 8.14 (Resilience: +1.35 RPO).
3. Achieved Impact Rate of +50.04 runs prevented per 100 direct impact deliveries (Z = +1.57).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 56.0] with median rank #10.0.
2. Top-10 retention probability under 1,000 resamples is 52.7%.
3. Competition exposure: 0 IPL balls (0%), 253 T20I balls (100%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Proven contributor (52.7% retention, median 10.0, [2, 56] CI).
