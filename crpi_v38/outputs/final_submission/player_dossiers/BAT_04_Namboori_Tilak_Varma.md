# CRPI v3.8 — Player Evidence Dossier
## #04 Batting Point Estimate: Namboori Tilak Varma

**Discipline:** Batting  
**Assigned Tactical Role:** Middle Order  
**Model C Point Rank:** #4 (CRPI Score: **58.79**)  
**Model D Sensitivity Rank:** #4 (CRPI Score: 58.63)  
**Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **48.5%** (Median Rank: **#11.0**, 90% CI: **[2.0, 32.0]**)  

---

### 1. Executive Assessment
Namboori Tilak Varma ranks **#4** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 58.79$). Evaluated across 52 independent pressure matches (873 high-pressure deliveries), Namboori Tilak Varma exhibits an impact rate of +38.11 runs added per 100 batter balls faced and a role-adjusted resilience delta of +46.82 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Moderate Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.22` (Raw Impact Rate: `+38.11 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.53` (Role-Adjusted Delta SR (strike-rate points): `+46.82`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.38` (Match MAD: `63.92`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.22) + 0.20(+1.53) - 0.20(+0.38) = 0.9637$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{52}{52 + 5.0} = 0.912$$
  $$CRPI_{shrunk} = 0.912 \times 0.9637 = 0.8791$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 0.8791, 0, 100) = \mathbf{58.79}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 52 matches
- **High-Pressure Balls Faced:** 873 balls
- **High-Pressure Runs Scored:** 1295 runs
- **High-Pressure Dismissals:** 32 outs
- **High-Pressure Strike Rate:** 148.34
- **High-Pressure Batting Average:** 40.47 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 1132.7 runs (129.8 exp SR)
- **Actual Runs Scored:** 1295 runs (148.3 act SR)
- **Situational Expected Dismissals:** 49.04 outs
- **Actual Dismissals Incurred:** 32 outs
- **Net Situational Runs Added ($NRA$):** **+332.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** 103.48 (287 low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** 103.48 ($k = 15.0$, Role Base: 134.97)
- **High-Pressure Crisis Strike Rate:** 148.34
- **Raw Crisis Delta:** +44.85 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.97 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+46.82 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 63.92 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.38
- **Consistency Assessment:** Higher match-to-match variance than population median; exhibits boom-or-bust clutch distribution.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 873 balls across 52 matches.
- **Qualification Threshold:** Exceeds both 120 balls (873 >= 120) and 10 matches (52 >= 10).
- **Shrinkage Factor Applied:** 0.912 (Regresses raw score toward role population mean by 8.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#4**
- **Bootstrap Median Rank:** **#11.0**
- **Rank Displacement (Median - Point):** +7.0 positions
- **90% Confidence Interval:** **[2.0, 32.0]** (Width: 30.0 ranks)
- **95% Confidence Interval:** **[2.0, 32.0]**
- **Top-10 Retention Probability:** **48.5%** (485 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 546 balls (62.5%)
- **International T20I (Tier 0.95):** 327 balls (37.5%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **58.79** vs Model D Score = **58.63** (Difference: +0.16).

---

### 10. Strongest Supporting Evidence
1. Delivered +332.7 net runs added above situational baseline across 52 pressure matches.
2. High-pressure strike rate of 148.3 vs situational role expectation of 135.0 (Resilience: +46.82).
3. Achieved Impact Rate of +38.11 runs added per 100 high-pressure balls faced (Z = +1.22).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [2.0, 32.0] with median rank #11.0.
2. Top-10 retention probability under 1,000 resamples is 48.5%, indicating vulnerability to match configuration.
3. Competition exposure: 546 IPL balls (63%), 327 T20I balls (37%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **MODERATE SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Core spine anchor (52m, 873b); median rank 11.0, [2, 32] CI, 48.5% retention.
