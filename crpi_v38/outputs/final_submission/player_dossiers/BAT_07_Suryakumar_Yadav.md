# CRPI v3.8 — Player Evidence Dossier
## #07 Batting Point Estimate: Suryakumar Yadav

**Discipline:** Batting  
**Assigned Tactical Role:** Middle Order  
**Model C Point Rank:** #7 (CRPI Score: **57.03**)  
**Model D Sensitivity Rank:** #7 (CRPI Score: 56.95)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **16.0%** (Median Rank: **#23.0**, 90% CI: **[5.0, 64.0]**)  

---

### 1. Executive Assessment
Suryakumar Yadav ranks **#7** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 57.03$). Evaluated across 44 independent pressure matches (578 high-pressure deliveries), Suryakumar Yadav exhibits an impact rate of +37.64 runs added per 100 batter balls faced and a role-adjusted resilience delta of +0.80 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.20` (Raw Impact Rate: `+37.64 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `-0.22` (Role-Adjusted Delta SR (strike-rate points): `+0.80`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.52` (Match MAD: `41.38`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.20) + 0.20(-0.22) - 0.20(-0.52) = 0.7831$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{44}{44 + 5.0} = 0.898$$
  $$CRPI_{shrunk} = 0.898 \times 0.7831 = 0.7032$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.7032, 0, 100) = \mathbf{57.03}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 44 matches
- **High-Pressure Balls Faced:** 578 balls
- **High-Pressure Runs Scored:** 977 runs
- **High-Pressure Dismissals:** 30 outs
- **High-Pressure Strike Rate:** 169.03
- **High-Pressure Batting Average:** 32.57 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 763.2 runs (132.0 exp SR)
- **Actual Runs Scored:** 977 runs (169.0 act SR)
- **Situational Expected Dismissals:** 30.38 outs
- **Actual Dismissals Incurred:** 30 outs
- **Net Situational Runs Added ($NRA$):** **+217.6 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 170.20 (406 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 170.20 ($k = 15.0$, Role Base: 134.97)
- **High-Pressure Crisis Strike Rate:** 169.03
- **Raw Crisis Delta:** -1.17 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.97 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+0.80 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 41.38 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.52
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 578 balls across 44 matches.
- **Qualification Threshold:** Exceeds both 120 balls (578 >= 120) and 10 matches (44 >= 10).
- **Shrinkage Factor Applied:** 0.898 (Regresses raw score toward role population mean by 10.2%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#7**
- **Bootstrap Median Rank:** **#23.0**
- **Rank Displacement (Median - Point):** +16.0 positions
- **90% Confidence Interval:** **[5.0, 64.0]** (Width: 59.0 ranks)
- **95% Confidence Interval:** **[5.0, 64.0]**
- **Top-10 Retention Probability:** **16.0%** (160 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 435 balls (75.3%)
- **International T20I (Tier 0.95):** 143 balls (24.7%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **57.03** vs Model D Score = **56.95** (Difference: +0.08).

---

### 10. Strongest Supporting Evidence
1. Delivered +217.6 net runs added above situational baseline across 44 pressure matches.
2. High-pressure strike rate of 169.0 vs situational role expectation of 135.0 (Resilience: +0.80).
3. Achieved Impact Rate of +37.64 runs added per 100 high-pressure balls faced (Z = +1.20).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [5.0, 64.0] with median rank #23.0.
2. Top-10 retention probability under 1,000 resamples is 16.0%, indicating vulnerability to match configuration.
3. Competition exposure: 435 IPL balls (75%), 143 T20I balls (25%).
4. Clustered in high-density talent corridor; negative crisis strike rate delta (-0.22) compared to baseline expectation.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Low retention (16.0%), median rank 23.0; score clustered in dense talent shoulder.
