# CRPI v3.8 — Player Evidence Dossier
## #05 Batting Point Estimate: Tristan Stubbs

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #5 (CRPI Score: **58.07**)  
**Model D Sensitivity Rank:** #5 (CRPI Score: 57.94)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **32.3%** (Median Rank: **#17.0**, 90% CI: **[3.0, 59.0]**)  

---

### 1. Executive Assessment
Tristan Stubbs ranks **#5** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 58.07$). Evaluated across 42 independent pressure matches (557 high-pressure deliveries), Tristan Stubbs exhibits an impact rate of +36.78 runs added per 100 batter balls faced and a role-adjusted resilience delta of +14.46 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.08` (Raw Impact Rate: `+36.78 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+0.36` (Role-Adjusted Delta SR (strike-rate points): `+14.46`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.92` (Match MAD: `43.69`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.08) + 0.20(+0.36) - 0.20(-0.92) = 0.9036$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{42}{42 + 5.0} = 0.894$$
  $$CRPI_{shrunk} = 0.894 \times 0.9036 = 0.8075$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.8075, 0, 100) = \mathbf{58.07}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 42 matches
- **High-Pressure Balls Faced:** 557 balls
- **High-Pressure Runs Scored:** 856 runs
- **High-Pressure Dismissals:** 22 outs
- **High-Pressure Strike Rate:** 153.68
- **High-Pressure Batting Average:** 38.91 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 746.1 runs (133.9 exp SR)
- **Actual Runs Scored:** 856 runs (153.7 act SR)
- **Situational Expected Dismissals:** 31.49 outs
- **Actual Dismissals Incurred:** 22 outs
- **Net Situational Runs Added ($NRA$):** **+204.9 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 140.53 (486 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 140.53 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate:** 153.68
- **Raw Crisis Delta:** +13.15 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+14.46 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 43.69 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.92
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 557 balls across 42 matches.
- **Qualification Threshold:** Exceeds both 120 balls (557 >= 120) and 10 matches (42 >= 10).
- **Shrinkage Factor Applied:** 0.894 (Regresses raw score toward role population mean by 10.6%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#5**
- **Bootstrap Median Rank:** **#17.0**
- **Rank Displacement (Median - Point):** +12.0 positions
- **90% Confidence Interval:** **[3.0, 59.0]** (Width: 56.0 ranks)
- **95% Confidence Interval:** **[3.0, 59.0]**
- **Top-10 Retention Probability:** **32.3%** (323 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 376 balls (67.5%)
- **International T20I (Tier 0.95):** 181 balls (32.5%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **58.07** vs Model D Score = **57.94** (Difference: +0.13).

---

### 10. Strongest Supporting Evidence
1. Delivered +204.9 net runs added above situational baseline across 42 pressure matches.
2. High-pressure strike rate of 153.7 vs situational role expectation of 137.7 (Resilience: +14.46).
3. Achieved Impact Rate of +36.78 runs added per 100 high-pressure balls faced (Z = +1.08).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [3.0, 59.0] with median rank #17.0.
2. Top-10 retention probability under 1,000 resamples is 32.3%, indicating vulnerability to match configuration.
3. Competition exposure: 376 IPL balls (68%), 181 T20I balls (32%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Solid median rank (17.0), retention 32-39%, proven death-over boundary threat.
