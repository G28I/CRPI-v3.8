# CRPI v3.8 — Player Evidence Dossier
## #09 Batting Point Estimate: Andre Russell

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #9 (CRPI Score: **56.34**)  
**Model D Sensitivity Rank:** #9 (CRPI Score: 56.25)  
**Reliability Classification:** **FRAGILE POINT ESTIMATE**  
**Bootstrap Top-10 Retention:** **21.4%** (Median Rank: **#30.0**, 90% CI: **[3.0, 96.0]**)  

---

### 1. Executive Assessment
Andre Russell ranks **#9** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 56.34$). Evaluated across 42 independent pressure matches (502 high-pressure deliveries), Andre Russell exhibits an impact rate of +42.83 runs added per 100 batter balls faced and a role-adjusted resilience delta of -7.84 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Fragile Point Estimate**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.25` (Raw Impact Rate: `+42.83 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `-0.41` (Role-Adjusted Delta SR (strike-rate points): `-7.84`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.20` (Match MAD: `63.85`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.25) + 0.20(-0.41) - 0.20(-0.20) = 0.7093$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{42}{42 + 5.0} = 0.894$$
  $$CRPI_{shrunk} = 0.894 \times 0.7093 = 0.6339$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.6339, 0, 100) = \mathbf{56.34}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 42 matches
- **High-Pressure Balls Faced:** 502 balls
- **High-Pressure Runs Scored:** 844 runs
- **High-Pressure Dismissals:** 29 outs
- **High-Pressure Strike Rate:** 168.13
- **High-Pressure Batting Average:** 29.10 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 672.2 runs (133.9 exp SR)
- **Actual Runs Scored:** 844 runs (168.1 act SR)
- **Situational Expected Dismissals:** 33.32 outs
- **Actual Dismissals Incurred:** 29 outs
- **Net Situational Runs Added ($NRA$):** **+215.0 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 177.27 (198 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 177.27 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate:** 168.13
- **Raw Crisis Delta:** -9.15 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **-7.84 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 63.85 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.20
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 502 balls across 42 matches.
- **Qualification Threshold:** Exceeds both 120 balls (502 >= 120) and 10 matches (42 >= 10).
- **Shrinkage Factor Applied:** 0.894 (Regresses raw score toward role population mean by 10.6%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#9**
- **Bootstrap Median Rank:** **#30.0**
- **Rank Displacement (Median - Point):** +21.0 positions
- **90% Confidence Interval:** **[3.0, 96.0]** (Width: 93.0 ranks)
- **95% Confidence Interval:** **[3.0, 96.0]**
- **Top-10 Retention Probability:** **21.4%** (214 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 365 balls (72.7%)
- **International T20I (Tier 0.95):** 137 balls (27.3%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **56.34** vs Model D Score = **56.25** (Difference: +0.09).

---

### 10. Strongest Supporting Evidence
1. Delivered +215.0 net runs added above situational baseline across 42 pressure matches.
2. High-pressure strike rate of 168.1 vs situational role expectation of 137.7 (Resilience: -7.84).
3. Achieved Impact Rate of +42.83 runs added per 100 high-pressure balls faced (Z = +1.25).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [3.0, 96.0] with median rank #30.0.
2. Top-10 retention probability under 1,000 resamples is 21.4%, indicating vulnerability to match configuration.
3. Competition exposure: 365 IPL balls (73%), 137 T20I balls (27%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **FRAGILE POINT ESTIMATE**
- **Strategic Recommendation:** Low retention (21.4%), median rank 30.0; score clustered in dense talent shoulder.
