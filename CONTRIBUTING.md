# Contributing & Scientific Engineering Standards — CRPI v3.8

Thank you for maintaining scientific rigor and computational cleanliness across **Cricket Pressure Reliability Intelligence (CRPI v3.8)**.

---

## 1. Mandatory Dataset & IP Governance (`CRPI-01`)

1. **Zero Proprietary Redistribution:** Raw proprietary ball-by-ball competition datasets (`Data/*.csv`) and unapproved derivative exports must **never** be committed or pushed to public remotes without explicit written redistribution clearance.
2. **Environment Variable Override:** Always locate data dynamically via `CRPI_DATA_DIR` or `crpi_v38.src.config.find_data_file(...)`. Never hardcode workstation paths (`C:/Users/...`) in scripts, tests, or documentation.

---

## 2. Protecting Authoritative Historical Locks

The official Rajasthan Royals SupeRR Selector Season 2 competition artifacts in `crpi_v38/outputs/final_submission/` (excluding dashboard presentation refinements) represent an **immutable historical baseline**:
- **Model C Parameters:** `kp = 5.0`, uniform competition tier multiplier `1.00`, component weights `60% Impact / 20% Resilience / -20% Repeatability MAD`.
- **Policy A Population:** `826` standard 20-over matches (`195,210` regular deliveries, `60,219` HP deliveries at `Q >= 70.0`), `129` qualified batters, `141` qualified bowlers.
- Any experimental modeling, alternative par structures, or prospective forecasting models must live strictly inside isolated research paths (e.g. `crpi_v38/research/...` or `crpi_v38/outputs/phase_7/...`) unless promoted by formal change governance.

---

## 3. Code Quality, Leakage Prevention & Testing Rules

1. **Causal Temporal Boundaries:** Any split evaluation must fit `determine_player_roles()`, pressure percentiles, par estimators, and hierarchical lookups strictly on `year <= train_end`.
2. **Clean-Room & Synthetic CI First:** Every bugfix or new formula must include pure-synthetic unit tests in `crpi_v38/tests/test_phase7_synthetic_ci.py` (tagged `@pytest.mark.synthetic_ci`) that execute without requiring proprietary CSVs.
3. **Bytecode & Scratch Hygiene:** Never commit `__pycache__/`, `*.pyc`, or temporary `scratch/` files (`.gitignore` enforces this automatically).
4. **Verify Before Merge:**
   ```bash
   # Pure synthetic CI check (zero proprietary data required):
   python -m pytest crpi_v38/tests/test_cricket_arithmetic.py crpi_v38/tests/test_phase7_synthetic_ci.py -v

   # Full local verification (when authorized local fixtures are mounted):
   python -m pytest crpi_v38/tests -v
   ```
