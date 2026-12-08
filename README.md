# CRPI v3.8 — Cricket Pressure Reliability Intelligence

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1) — Phase 7 Independent Scientific Validation & Franchise Intelligence Enhancement  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation`  
**Author:** Ramakrishna Chitiprolu  

> [!IMPORTANT]
> **Data Governance & Public Repository Notice (`CRPI-01`):** Upstream `github.com/G28I/CRPI-v3.8` (`main`) is public while raw competition ball-by-ball CSVs (`Data/*.csv`) carry unresolved third-party redistribution rights. No newly generated competition-derived artifacts are pushed to public remotes while this restriction holds. Automated GitHub Actions CI runs strictly on zero-proprietary-data synthetic fixtures (`crpi_v38/tests/test_phase7_synthetic_ci.py`).

---

## 1. Authoritative Historical Submission Locks (Unchanged)

All official Round 1 competition selections, scores, rankings, player dossiers, and reports under `crpi_v38/outputs/final_submission/` (all `122` non-dashboard submission deliverables) remain **100% immutable** and verified against baseline SHA-256 checksums (`585ea00`):

- **Primary Model:** **Model C** (`kp = 5.0` match shrinkage, uniform tier multiplier `m_tier = 1.00`)
- **Component Weights:** Situational Impact **60%**, Role-Stratified Resilience **20%**, Match Repeatability MAD **-20%**
- **Policy A Population:** **826** standard 20-over matches (`2022–2026`; IPL `360`, T20I `436`, Emerging Asia Cups `30`), **195,210** regular deliveries (`60,219` high-pressure deliveries at `Q >= 70.0`)
- **Qualified Pool:** **129** Batters & **141** Bowlers (**270** discipline records, **214** distinct human players)

---

## 2. Phase 7 Independent Scientific Findings Summary

1. **Clean-Room Mathematical Parity (`Phase 7.1`):** Zero-shared-import scalar reference engine (`independent_reference.py`) verified `0` delivery legality/run/wicket discrepancies across all `195,210` Policy A deliveries, `3.55e-14` Batting & `2.13e-14` Bowling parity against production Model C (`7.11e-15` vs locked CSVs, `0` rank diffs). Audited **9 defects (`DEF-P7-01`..`09`)** plus `DEF-P7-10`, repairing all production edge/portability defects with zero change (`<= 1e-13`) to locked outputs.
2. **Temporal Leakage Remediation (`Phase 7.2`):** Proved fitting `determine_player_roles()` across full `2022–2026` leaks future knowledge into historical splits (`191/707` batters, `max_delta = 10.87`; `203/508` bowlers, `max_delta = 34.94` when post-2024 data is perturbed). Chronological role isolation achieves **exact `0.0` perturbation invariance**.
3. **Baseline-Aware & Role-Aware 1,000-Replicate Bootstrap (`Phase 7.3`):** Vectorized exact match-multiplicity bootstrap (`2.84e-14` parity, `354.78 s`, `MCSE <= 1.58%`) re-fits dynamic roles, dynamic par, expanding `Q`, and hierarchical lookups per draw. Exposes high role-switching fragility for **Kagiso Rabada (`55.9%` switch; retention drops `23.2% -> 5.5%`)** and **Tristan Stubbs (`38.6%` switch; CI `+29.6%`)**, while confirming stable anchors (**Abrar Ahmed `68.9%`**, **Akeal Hosein Bowling `66.6%`**).
4. **Construct Validity, Dynamic Par & Shrinkage (`Phase 7.4`):** `Q >= 70` sharply isolates high execution adversity (`6.86%` wicket rate vs `4.32%` low pressure, `18.75` mean RRR) yet correlates negatively with single-ball win-probability leverage (`rho = -0.38` Inn1, `-0.27` Inn2). Trailing tier par cuts OOT Innings 1 par MAE (`31.38 -> 30.15` runs). Variance-ratio Empirical Bayes implies stronger shrinkage (`kp_EB = 15.79` Bat, `53.33` Bowl) for prospective tasks.
5. **Cross-Competition Calibration (`Phase 7.5`):** Uniform `m_tier = 1.00` leaves systematic HP residuals (`+6.08` IPL vs `+1.47` T20I vs `-10.37` Emerging runs/100b). Within-player paired crossover correlation is weak (`rho = 0.16` Bat, `0.13` Bowl).
6. **Track A vs Track B Forecasting Honesty (`Phase 7.6`):** CRPI Model C provides genuine Track A retrospective signal ($\rho = 0.32\text{–}0.48$ vs raw averages), while strict walk-forward Track B evaluation proves single-season future HP-only prediction is dominated by noise (`rho ~ 0`). Heavy Empirical Bayes (`k = 300b`) and Ridge/Lasso predicting all-delivery context impact achieve reproducible generalization ($\rho = +0.18\text{–}0.30$), whereas shallow GBR overfits cleanly demonstrated (`MODEL_SELECTION_DECISION_REGISTER.md`).
7. **Tactical Matchup Intelligence (`Phase 7.7`):** Quantifies observable ball-by-ball splits (`vs Pace/Spin`, `vs RHB/LHB`, `Setting Inn1 vs Chasing Inn2`) across all `270` qualified records alongside reliability-gated shortlists.
8. **Reproducibility & CI (`Phase 7.8 / 7.9`):** `136/136` local tests passing (`0` failed, `0` skipped); `8/8` synthetic CI tests passing with empty `CRPI_DATA_DIR`.

---

## 3. Quickstart & Verification

```bash
# Install verified environment
pip install -r requirements-lock.txt

# Execute zero-proprietary-data CI tests cleanly (no raw Data/*.csv required)
python -m pytest crpi_v38/tests/test_cricket_arithmetic.py crpi_v38/tests/test_phase7_synthetic_ci.py -v

# Execute complete local suite (requires mounted datasets)
python -m pytest crpi_v38/tests -v
```

Open the Phase 7 executive & analyst dashboard at [index.html](crpi_v38/outputs/phase_7/professional_release/dashboard/index.html). See [GOVERNANCE_STANDARDS.md](crpi_v38/docs/governance/GOVERNANCE_STANDARDS.md) and [REPRODUCIBILITY_GUIDE.md](crpi_v38/docs/reproducibility/REPRODUCIBILITY_GUIDE.md) for architecture and compliance details.
