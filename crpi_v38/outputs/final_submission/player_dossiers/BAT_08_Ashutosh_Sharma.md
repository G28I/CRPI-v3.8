# CRPI v3.8 — Player Evidence Dossier
## #08 Batting Point Estimate: Ashutosh Sharma

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #8 (CRPI Score: **56.56**)  
**Model D Sensitivity Rank:** #8 (CRPI Score: 56.54)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **12.8%** (Median Rank: **#34.0**, 90% CI: **[6.0, 92.0]**)  

---

### 1. Executive Assessment
Ashutosh Sharma ranks **#8** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 56.56$). Evaluated across 25 independent pressure matches (296 high-pressure deliveries), Ashutosh Sharma exhibits an impact rate of +32.30 runs added per 100 batter balls faced and a role-adjusted resilience delta of +13.89 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+0.96` (Raw Impact Rate: `+32.30 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+0.34` (Role-Adjusted Delta SR (strike-rate points): `+13.89`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.73` (Match MAD: `48.94`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+0.96) + 0.20(+0.34) - 0.20(-0.73) = 0.7875$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{25}{25 + 5.0} = 0.833$$
  $$CRPI_{shrunk} = 0.833 \times 0.7875 = 0.6563$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.6563, 0, 100) = \mathbf{56.56}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 25 matches
- **High-Pressure Balls Faced:** 296 balls
- **High-Pressure Runs Scored:** 499 runs
- **High-Pressure Dismissals:** 18 outs
- **High-Pressure Strike Rate:** 168.58
- **High-Pressure Batting Average:** 27.72 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 433.6 runs (146.5 exp SR)
- **Actual Runs Scored:** 499 runs (168.6 act SR)
- **Situational Expected Dismissals:** 21.02 outs
- **Actual Dismissals Incurred:** 18 outs
- **Net Situational Runs Added ($NRA$):** **+95.6 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 156.00 (50 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 156.00 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate:** 168.58
- **Raw Crisis Delta:** +12.58 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+13.89 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 48.94 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.73
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 296 balls across 25 matches.
- **Qualification Threshold:** Exceeds both 120 balls (296 >= 120) and 10 matches (25 >= 10).
- **Shrinkage Factor Applied:** 0.833 (Regresses raw score toward role population mean by 16.7%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#8**
- **Bootstrap Median Rank:** **#34.0**
- **Rank Displacement (Median - Point):** +26.0 positions
- **90% Confidence Interval:** **[6.0, 92.0]** (Width: 86.0 ranks)
- **95% Confidence Interval:** **[6.0, 92.0]**
- **Top-10 Retention Probability:** **12.8%** (128 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 290 balls (98.0%)
- **International T20I (Tier 0.95):** 0 balls (0.0%)
- **Emerging Leagues (Tier 0.85):** 6 balls (2.0%)
- **Model Sensitivity:** Model C Score = **56.56** vs Model D Score = **56.54** (Difference: +0.02).

---

### 10. Strongest Supporting Evidence
1. Delivered +95.6 net runs added above situational baseline across 25 pressure matches.
2. High-pressure strike rate of 168.6 vs situational role expectation of 137.7 (Resilience: +13.89).
3. Achieved Impact Rate of +32.30 runs added per 100 high-pressure balls faced (Z = +0.96).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [6.0, 92.0] with median rank #34.0.
2. Top-10 retention probability under 1,000 resamples is 12.8%, indicating vulnerability to match configuration.
3. Competition exposure: 290 IPL balls (98%), 0 T20I balls (0%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Low retention (12.8%), median rank 34.0; score clustered in dense talent shoulder.
