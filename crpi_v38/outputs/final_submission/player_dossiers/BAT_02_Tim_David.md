# CRPI v3.8 — Player Evidence Dossier
## #02 Batting Point Estimate: Tim David

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #2 (CRPI Score: **59.39**)  
**Model D Sensitivity Rank:** #2 (CRPI Score: 59.19)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **38.9%** (Median Rank: **#15.0**, 90% CI: **[2.0, 64.0]**)  

---

### 1. Executive Assessment
Tim David ranks **#2** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 59.39$). Evaluated across 46 independent pressure matches (520 high-pressure deliveries), Tim David exhibits an impact rate of +53.97 runs added per 100 batter balls faced and a role-adjusted resilience delta of -3.29 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.56` (Raw Impact Rate: `+53.97 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `-0.25` (Role-Adjusted Delta SR (strike-rate points): `-3.29`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.77` (Match MAD: `47.82`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.56) + 0.20(-0.25) - 0.20(-0.77) = 1.0406$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{46}{46 + 5.0} = 0.902$$
  $$CRPI_{shrunk} = 0.902 \times 1.0406 = 0.9386$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.9386, 0, 100) = \mathbf{59.39}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 46 matches
- **High-Pressure Balls Faced:** 520 balls
- **High-Pressure Runs Scored:** 909 runs
- **High-Pressure Dismissals:** 24 outs
- **High-Pressure Strike Rate:** 174.81
- **High-Pressure Batting Average:** 37.88 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 726.7 runs (139.7 exp SR)
- **Actual Runs Scored:** 909 runs (174.8 act SR)
- **Situational Expected Dismissals:** 33.83 outs
- **Actual Dismissals Incurred:** 24 outs
- **Net Situational Runs Added ($NRA$):** **+280.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 179.41 (646 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 179.41 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate:** 174.81
- **Raw Crisis Delta:** -4.60 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **-3.29 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 47.82 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.77
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 520 balls across 46 matches.
- **Qualification Threshold:** Exceeds both 120 balls (520 >= 120) and 10 matches (46 >= 10).
- **Shrinkage Factor Applied:** 0.902 (Regresses raw score toward role population mean by 9.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#2**
- **Bootstrap Median Rank:** **#15.0**
- **Rank Displacement (Median - Point):** +13.0 positions
- **90% Confidence Interval:** **[2.0, 64.0]** (Width: 62.0 ranks)
- **95% Confidence Interval:** **[2.0, 64.0]**
- **Top-10 Retention Probability:** **38.9%** (389 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 308 balls (59.2%)
- **International T20I (Tier 0.95):** 212 balls (40.8%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **59.39** vs Model D Score = **59.19** (Difference: +0.20).

---

### 10. Strongest Supporting Evidence
1. Delivered +280.7 net runs added above situational baseline across 46 pressure matches.
2. High-pressure strike rate of 174.8 vs situational role expectation of 137.7 (Resilience: -3.29).
3. Achieved Impact Rate of +53.97 runs added per 100 high-pressure balls faced (Z = +1.56).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [2.0, 64.0] with median rank #15.0.
2. Top-10 retention probability under 1,000 resamples is 38.9%, indicating vulnerability to match configuration.
3. Competition exposure: 308 IPL balls (59%), 212 T20I balls (41%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Solid median rank (15.0), retention 32-39%, proven death-over boundary threat.
