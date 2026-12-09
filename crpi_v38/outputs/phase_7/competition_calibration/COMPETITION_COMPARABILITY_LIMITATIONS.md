# COMPETITION_COMPARABILITY_LIMITATIONS.md — Honest Boundaries on Pooling IPL, T20I, and Emerging Competitions

**Stage:** Phase 7.5 — Competition Comparability Limitations  
**Scope:** Locked Policy A Corpus (`IPL = 360`, `T20I = 436`, `Emerging = 30`, `0` ICC T20 World Cups present in `competitions.csv`)

---

## 1. Documented Structural Limits

1. **Non-Uniform Era Inflation & Lagged Baseline Drift (`+0.061` IPL HP vs `-0.104` Emerging HP):**
   Because expected baselines shrink toward global phase priors (`k=30`) and lag prior years (`<= y-1`), fast-accelerating IPL seasons (2024–2026) receive positive batting residuals (`+6.08` runs/100b in HP) while slower Emerging scoring receives negative residuals (`-10.37` runs/100b). Pure `m_tier = 1.00` uniform weighting cannot fully separate environment scoring drift from individual skill without competition-specific contemporary baselines.
2. **Low Within-Player Cross-Format Rank Correlation ($\rho = 0.13\text{–}0.16$):**
   Among `54` crossover batters and `69` crossover bowlers with `>= 40` HP balls in both IPL and T20I, IPL HP impact and T20I HP impact exhibit non-significant rank agreement ($p = 0.255$ batting, $p = 0.293$ bowling). Squad composition, home conditions, opposing bowling quality (e.g., associate/developing T20I fixtures vs deep IPL lineups), and tactical role shifts differ materially between domestic franchise and bilateral T20I play.
3. **Absent ICC T20 World Cup Coverage & Small Emerging Sample:**
   Direct audit of `Data/competitions.csv` and `primary_pressure_baseline.parquet` verified **zero ICC Men's T20 World Cup matches** in the provided corpus; international marquee coverage comes from Asia Cup editions (`Mens Twenty20 Asia Cup 2022` `13` matches, `Asia Cup T20 Qualifiers 2022` `6` matches, `Asia Cup 2025` `19` matches) and bilateral/tri-series (`398` matches). Tier 3 Emerging comprises `30` matches (`Mens T20 Emerging Teams Asia Cup 2024` + `Asia Cup Rising Stars 2025`).
4. **Consequence for Top-10 Ranking & Scouting:**
   Locking `m_tier = 1.00` avoids subjective arbitrary tier multipliers (e.g. `0.95 / 0.85` from earlier Model B sensitivity), preserving transparent mathematical neutrality — **provided** management also views **IPL-only vs T20I-split breakdown (`Phase 7.5 LOCO & Phase 7.7 Tactical Profile`)** before generalizing T20I/Emerging rank leaders directly to IPL match-day expectations.
