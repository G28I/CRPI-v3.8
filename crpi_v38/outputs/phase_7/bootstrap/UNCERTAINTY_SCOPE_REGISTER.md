# UNCERTAINTY_SCOPE_REGISTER.md — Sources of Uncertainty Tracked vs Conditionally Held Fixed

**Stage:** Phase 7.3 — Parametric, Sampling & Pipeline Uncertainty Inventory

| Uncertainty Source | Phase 6.2.3 Bootstrap (`N=1,000`) | Phase 7.3 FR-BA (`N=1,000`) | Phase 7.3 DR-BA (`N=1,000`) | Measured Empirical Impact |
|---|---|---|---|---|
| **1. Match Sampling Variance (Season × Tier Block Resampling)** | Quantified (`seed=42`) | Quantified | Quantified | Primary driver of ~`50–90` rank CI widths on `15–55` match player records |
| **2. Qualification Gate Boundary Failures (`>=120b, >=10m`)** | Quantified (`N=1,000` uncond vs `N=elig` cond) | Quantified | Quantified | Shifts Matthew Wade (`6.3%` fail DR-BA) & Sai Kishore (`24.6%` fail DR-BA) |
| **3. Causal `expected_remaining_runs` & Expanding `Q >= 70.0` Partition** | **Held Fixed** (`primary_pressure_baseline`) | **Re-fitted per replicate** | **Re-fitted per replicate** | Lowers Sai Kishore retention `74.4% -> 65.9%`; adds `+4–12` rank CI width across `100%`-qualified elites |
| **4. 4-Level Hierarchical Expected-Performance Lookups (`k=30`)** | **Held Fixed** | **Re-fitted per replicate** | **Re-fitted per replicate** | Propagates baseline parameter uncertainty (~`-2.2%` mean Top-10 retention adjustment) |
| **5. Player Role Classification Boundaries (`determine_player_roles`)** | **Held Fixed** | Held Fixed | **Re-fitted per replicate** | Critical hidden sensitivity for boundary players (`Kagiso Rabada 55.9%`, `Akeal Hosein Bat 51.3%`, `Stubbs 38.6%`, `Overton 22.2%`, `David 19.8%`) |
| **6. Model Hyperparameters (`Q=70`, `kp=5`, weights `60/20/20`, `k=30`)** | Locked Constants | Locked Constants | Locked Constants | Evaluated orthogonally via 36-cell grid in Phase 7.4 (`PARAMETER_INTERACTION_RESULTS.csv`) |
| **7. Delivery-Level Autocorrelation / Cluster Dependence Beyond Match** | Inherited via Whole-Match Block Resampling | Same | Same | Preserved identically by match-block unit resampling (`826` independent match units) |
