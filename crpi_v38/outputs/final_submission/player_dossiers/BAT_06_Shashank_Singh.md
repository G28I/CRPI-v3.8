# CRPI v3.8 — Player Evidence Dossier
## #06 Batting Point Estimate: Shashank Singh

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #6 (CRPI Score: **57.90**)  
**Model D Sensitivity Rank:** #6 (CRPI Score: 57.90)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **38.9%** (Median Rank: **#15.0**, 90% CI: **[1.0, 61.0]**)  

---

### 1. Executive Assessment
Shashank Singh ranks **#6** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 57.90$). Evaluated across 30 independent pressure matches (376 high-pressure deliveries), Shashank Singh exhibits an impact rate of +58.95 runs added per 100 batter balls faced and a role-adjusted resilience delta of +24.04 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.70` (Raw Impact Rate: `+58.95 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+0.68` (Role-Adjusted Delta SR (strike-rate points): `+24.04`)
  - **Standardized Repeatability ($Z_{mad}$):** `+1.17` (Match MAD: `102.55`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.70) + 0.20(+0.68) - 0.20(+1.17) = 0.9219$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{30}{30 + 5.0} = 0.857$$
  $$CRPI_{shrunk} = 0.857 \times 0.9219 = 0.7902$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.7902, 0, 100) = \mathbf{57.90}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 30 matches
- **High-Pressure Balls Faced:** 376 balls
- **High-Pressure Runs Scored:** 640 runs
- **High-Pressure Dismissals:** 13 outs
- **High-Pressure Strike Rate:** 170.21
- **High-Pressure Batting Average:** 49.23 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 528.8 runs (140.7 exp SR)
- **Actual Runs Scored:** 640 runs (170.2 act SR)
- **Situational Expected Dismissals:** 24.05 outs
- **Actual Dismissals Incurred:** 13 outs
- **Net Situational Runs Added ($NRA$):** **+221.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 147.49 (179 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 147.49 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate:** 170.21
- **Raw Crisis Delta:** +22.73 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+24.04 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 102.55 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +1.17
- **Consistency Assessment:** Higher match-to-match variance than population median; exhibits boom-or-bust clutch distribution.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 376 balls across 30 matches.
- **Qualification Threshold:** Exceeds both 120 balls (376 >= 120) and 10 matches (30 >= 10).
- **Shrinkage Factor Applied:** 0.857 (Regresses raw score toward role population mean by 14.3%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#6**
- **Bootstrap Median Rank:** **#15.0**
- **Rank Displacement (Median - Point):** +9.0 positions
- **90% Confidence Interval:** **[1.0, 61.0]** (Width: 60.0 ranks)
- **95% Confidence Interval:** **[1.0, 61.0]**
- **Top-10 Retention Probability:** **38.9%** (389 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 376 balls (100.0%)
- **International T20I (Tier 0.95):** 0 balls (0.0%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **57.90** vs Model D Score = **57.90** (Difference: +0.00).

---

### 10. Strongest Supporting Evidence
1. Delivered +221.7 net runs added above situational baseline across 30 pressure matches.
2. High-pressure strike rate of 170.2 vs situational role expectation of 137.7 (Resilience: +24.04).
3. Achieved Impact Rate of +58.95 runs added per 100 high-pressure balls faced (Z = +1.70).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 61.0] with median rank #15.0.
2. Top-10 retention probability under 1,000 resamples is 38.9%, indicating vulnerability to match configuration.
3. Competition exposure: 376 IPL balls (100%), 0 T20I balls (0%).
4. High match-to-match volatility (MAD = 102.55, Z_MAD = +1.17); boom-or-bust clutch performance profile.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Solid median rank (15.0), retention 32-39%, proven death-over boundary threat.
