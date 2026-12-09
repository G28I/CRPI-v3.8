# TECHNICAL_METHODOLOGY_REPORT.md — End-to-End Scientific Report (Reconciled via Phase 7.10)

**Framework:** CRPI v3.8 (Independent Scientific Validation & Governance Closure)  
**Locked Historical Benchmark:** `826` standard 20-over matches (`195,210` regular deliveries, `60,219` high-pressure deliveries at `Q >= 70.0`), `129` Batters, `141` Bowlers (`270` records, `214` distinct players), Model C (`kp=5.0, m_tier=1.00, 60/20/-20`).

---

## 1. Clean-Room Parity & Historical Lock Restoration (`Phase 7.1` & `7.10.1`)
- Independent scalar implementation (`independent_reference.py`) passed `11/11` synthetic cases, `0` accounting diffs on `195,210` deliveries, `3.55e-14` (Batting) & `2.13e-14` (Bowling) vs production, and `7.11e-15` vs locked submission CSVs (`0` rank diffs).
- **Submission Immutability Restored:** `crpi_v38/outputs/final_submission/` (`133/133` files) verified SHA-256 bit-identical to `main@585ea00a` (`git diff` empty); `build_phase7_dashboard.py` treats historical artifacts read-only.

## 2. Live Sensitivity Calculations & Nested Chronological Forecasting (`Phases 7.10.3–7.10.5`)
- Eliminated hardcoded smoothing (`k={15,30,60}` actually gives `10/10`), resilience (`Uniform Q<50` gives `6/10` Bat), and Top-20 competition tier (`8 IPL / 12 T20I` Bowling in Model C) outputs from `phase5_validation_engine.py`.
- Rebuilt walk-forward forecasting (`chronological_forecasting.py`) fits player roles, dynamic par, percentiles, hierarchical lookups, scalers, EB role means, and model parameters independently at every inner (`<= tr_end - 1`) and outer (`<= tr_end`) boundary, freezing predictions prior to future participation filtering (`Tests A–E = 0.0`).

## 3. Baseline-Aware & Role-Aware 1,000-Replicate Bootstrap (`Phase 7.3` & `7.10.8`)
- Vectorized match-multiplicity bootstrap completed `1,000` replicates in `354.78 s` (`MCSE <= 1.58%`, split-half `rho = 0.9788 / 0.9500`) and passed **10 deterministic stress replicate comparisons** against naive full-dataframe refitting (`<= 4.97e-14` Bat, `<= 2.84e-14` Bowl, `0` identity/qual/rank diffs).

## 4. Construct Validity, Dynamic Par, Competition Calibration & Forecasting (`Phases 7.4–7.7` & `7.10.7`)
- `Q >= 70` isolates high execution adversity (`6.86%` vs `4.32%` wicket rate, `18.75 RPO`), inversely correlated with single-ball win-probability leverage (`-0.38` Inn1, `-0.27` Inn2).
- Under uniform `m_tier=1.00`, IPL HP exhibits `+6.08` mean batting residuals vs `-10.37` Emerging HP (`rho = 0.16` Bat / `0.13` Bowl within-player IPL-to-T20I crossover).
- Reconciled historical Phase 5.1 OOT correlations (`n=82/90/58/64`: `+0.1457/+0.0253/-0.1639/+0.0087`) exactly using `Model D` (`P7-R06`). Paired leakage-free Track B tests find **0/36 `target_all_impact` superiority** for any shrinkage/ML/CRPI predictor over Conventional Career SR/Econ (`P7-R07`), rejecting shallow `GBR` for overfitting.

## 5. Locked Dependencies & Isolated Verification (`Phases 7.8` & `7.10.9`)
- Aligned `pyproject.toml` and `.github/workflows/ci.yml` to `>=3.12` enforcing `requirements-lock.txt`, suppressed silent `Data/` fallback under `CRPI_STRICT_DATA_DIR=1`, verified isolated data-free CI execution (`13/13` tests pass in clean temp copy), and re-verified the complete suite locally.
