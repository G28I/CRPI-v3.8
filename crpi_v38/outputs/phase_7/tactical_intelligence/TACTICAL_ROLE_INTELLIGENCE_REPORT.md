# TACTICAL_ROLE_INTELLIGENCE_REPORT.md — Observable Matchup, Phase & Innings Profiling

**Stage:** Phase 7.7 — Tactical Role Intelligence Matrix (`270` Qualified Records)  
**Backing Data:** [PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/tactical_intelligence/PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv)

*Methodological Note: Every rate and split below is computed strictly from observable ball-by-ball fields (`pace_or_spin`, `batting_type`, `bowling_type`, `phase`, `innings`) on high-pressure (`Q >= 70`) deliveries. Context splits with fewer than 15 balls are suppressed (`NaN`).*

---

## 1. Top 10 Batters — Tactical Matchup & Innings Context Profiles (CRPI Impact = runs added / 100b)

| Rank | Batter | Role (Hand) | Death Share | `vs Pace` Impact (SR) | `vs Spin` Impact (SR) | Setting `Inn 1` Impact | Chasing `Inn 2` Impact | Tactical Archetype Diagnosis |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | Matthew Wade | Finisher (LHB) | 84.1% | **+75.9** (161.7) | **-4.0** (124.2) | +16.1 | **+88.7** | Pace-dominant death chasing specialist |
| 2 | Tim David | Finisher (RHB) | 61.5% | **+66.4** (190.0) | +11.5 (122.9) | +55.0 | +52.9 | Symmetric setting/chasing pace-hitting finisher |
| 3 | Naman Dhir | Top Order (RHB) | 52.1% | +58.8 (181.5) | **+66.8** (188.9) | +43.6 | **+88.0** | Balanced pace-and-spin hitter with chasing surge |
| 4 | Namboori Tilak Varma | Middle Order (LHB) | 29.7% | +39.6 (160.6) | +36.1 (131.4) | +25.4 | **+51.7** | All-phase, zero-matchup-weakness chase anchor |
| 5 | Tristan Stubbs | Finisher (RHB) | 34.3% | +37.6 (156.6) | +35.4 (148.8) | +17.4 | **+51.6** | Balanced pace/spin middle-to-death accelerator |
| 6 | Shashank Singh | Finisher (RHB) | 49.7% | **+61.2** (182.7) | **+55.3** (150.3) | +52.0 | **+64.0** | High-impact dual pace/spin finisher across both innings |
| 7 | Suryakumar Yadav | Middle Order (RHB) | 24.4% | +38.8 (180.8) | +36.1 (153.6) | **+46.0** | +30.0 | Middle-over pace/spin tempo controller (`+46` Inn 1) |
| 8 | Ashutosh Sharma | Finisher (RHB) | 61.1% | **+50.8** (183.2) | **-4.6** (139.4) | +1.9 | **+50.0** | Polarized chase-heavy pace finisher |
| 9 | Andre Russell | Finisher (RHB) | 51.6% | +42.4 (163.9) | +43.6 (176.5) | **+66.6** | +6.1 | First-innings target setter (`+66.6` Inn1 vs `+6.1` Inn2) |
| 10 | David Miller | Middle Order (LHB) | 27.9% | +8.9 (150.5) | **+55.2** (173.6) | -6.9 | **+42.5** | Chasing spin-hitter (`+55.2` vs Spin, `+42.5` Inn2) |

---

## 2. Top 10 Bowlers — Handedness & Phase Containment Profiles (CRPI Impact = runs prevented / 100b)

| Rank | Bowler | Role (Style) | PP / Death Share (%) | `vs RHB` Impact (Econ) | `vs LHB` Impact (Econ) | Tactical Matchup Diagnosis |
|---:|---|---|---:|---:|---:|---|
| 1 | Sai Kishore | Middle Spec (SLA) | 3.6% / 34.9% | **+65.0** | **+55.3** | Balanced left-arm spinner across middle & late death overs |
| 2 | Akeal Hosein | Multi-Phase (SLA) | 13.4% / 10.5% | +59.1 | +41.0 | Early/middle multi-phase containment (`PP 13.4%`) |
| 3 | Abrar Ahmed | Middle Spec (LB) | 4.2% / 27.6% | **+61.7** | **+63.9** | Exceptional symmetry vs both RHB and LHB (`+62/+64`) |
| 4 | Sunil Narine | Middle Spec (OB) | 1.3% / 24.8% | +43.1 | +43.1 | Identical `+43.1` runs prevented per 100b vs both hands |
| 5 | Mohammad Nawaz | Middle Spec (SLA) | 2.4% / 14.6% | +49.5 | +57.0 | Middle-over orthodox spin choke (`>83%` middle share) |
| 6 | Sufiyan Muqeem | Middle Spec (LAC) | 0.0% / 25.4% | **+69.9** | +38.4 | Sharp right-hander wrist-spin advantage (`+69.9` vs RHB) |
| 7 | Mahedi Hasan | Multi-Phase (OB) | 13.7% / 17.6% | **+52.6** | **-2.4** | Sharp handedness split: deploy vs RHB-heavy lineups only |
| 8 | Kagiso Rabada | PP Spec (RF) | 14.3% / **54.9%** | +26.4 | **-16.0** | High HP death-over exposure (`54.9%`); protect vs LHB |
| 9 | Jamie Overton | Middle Spec (RF) | 0.8% / **49.8%** | **+51.0** | +15.4 | High-pace hard-length/death specialist stronger vs RHB |
| 10 | Mohit Sharma | Death Spec (RMF) | 0.0% / **64.7%** | +33.4 | +30.9 | Balanced pure death specialist (`64.7%` HP death share) |
