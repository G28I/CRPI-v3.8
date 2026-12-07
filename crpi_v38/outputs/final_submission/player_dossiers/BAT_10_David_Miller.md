# CRPI v3.8 — Player Evidence Dossier
## #10 Batting Point Estimate: David Miller

**Discipline:** Batting  
**Assigned Tactical Role:** Middle Order  
**Model C Point Rank:** #10 (CRPI Score: **56.04**)  
**Model D Sensitivity Rank:** #10 (CRPI Score: 55.94)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **14.7%** (Median Rank: **#26.0**, 90% CI: **[6.0, 73.0]**)  

---

### 1. Executive Assessment
David Miller ranks **#10** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 56.04$). Evaluated across 55 independent pressure matches (652 high-pressure deliveries), David Miller exhibits an impact rate of +26.06 runs added per 100 batter balls faced and a role-adjusted resilience delta of +32.89 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+0.77` (Raw Impact Rate: `+26.06 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.00` (Role-Adjusted Delta SR (strike-rate points): `+32.89`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.01` (Match MAD: `54.57`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+0.77) + 0.20(+1.00) - 0.20(+0.01) = 0.6594$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{55}{55 + 5.0} = 0.917$$
  $$CRPI_{shrunk} = 0.917 \times 0.6594 = 0.6044$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.6044, 0, 100) = \mathbf{56.04}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 55 matches
- **High-Pressure Balls Faced:** 652 balls
- **High-Pressure Runs Scored:** 1037 runs
- **High-Pressure Dismissals:** 33 outs
- **High-Pressure Strike Rate:** 159.05
- **High-Pressure Batting Average:** 31.42 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 875.9 runs (134.3 exp SR)
- **Actual Runs Scored:** 1037 runs (159.0 act SR)
- **Situational Expected Dismissals:** 33.88 outs
- **Actual Dismissals Incurred:** 33 outs
- **Net Situational Runs Added ($NRA$):** **+169.9 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 128.12 (64 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 128.12 ($k = 15.0$, Role Base: 134.97)
- **High-Pressure Crisis Strike Rate:** 159.05
- **Raw Crisis Delta:** +30.92 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.97 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+32.89 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 54.57 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.01
- **Consistency Assessment:** Higher match-to-match variance than population median; exhibits boom-or-bust clutch distribution.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 652 balls across 55 matches.
- **Qualification Threshold:** Exceeds both 120 balls (652 >= 120) and 10 matches (55 >= 10).
- **Shrinkage Factor Applied:** 0.917 (Regresses raw score toward role population mean by 8.3%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#10**
- **Bootstrap Median Rank:** **#26.0**
- **Rank Displacement (Median - Point):** +16.0 positions
- **90% Confidence Interval:** **[6.0, 73.0]** (Width: 67.0 ranks)
- **95% Confidence Interval:** **[6.0, 73.0]**
- **Top-10 Retention Probability:** **14.7%** (147 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 433 balls (66.4%)
- **International T20I (Tier 0.95):** 219 balls (33.6%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **56.04** vs Model D Score = **55.94** (Difference: +0.10).

---

### 10. Strongest Supporting Evidence
1. Delivered +169.9 net runs added above situational baseline across 55 pressure matches.
2. High-pressure strike rate of 159.0 vs situational role expectation of 135.0 (Resilience: +32.89).
3. Achieved Impact Rate of +26.06 runs added per 100 high-pressure balls faced (Z = +0.77).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [6.0, 73.0] with median rank #26.0.
2. Top-10 retention probability under 1,000 resamples is 14.7%, indicating vulnerability to match configuration.
3. Competition exposure: 433 IPL balls (66%), 219 T20I balls (34%).
4. Primary volume anchor is 2022 IPL championship campaign; rank drops to #75 when evaluated on 2023-2026 data alone.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Low retention (14.7%), median rank 26.0; score clustered in dense talent shoulder.
