"""
run_model_c_bootstrap_1000.py
CRPI v3.8 Phase 6.1 — Exact Full-Pipeline Stratified Match-Level Block Bootstrap under Model C.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Executes 1,000 iterations of stratified match-level block bootstrap strictly under Model C (kp=5.0, tier_multiplier=1.00).
Refits all components in every replicate:
- Sample aggregations (balls, runs, outs/wkts, added/prevented, match counts).
- Match-level MAD across qualified match rates.
- Role baseline and reference population parameters.
- Standardized Z-scores (Impact 60%, Resilience 20%, MAD -20%).
- Empirical Bayes shrinkage weights w_i = n_i / (n_i + 5.0).
- Strict Model C scoring (tier_mult = 1.00, crpi_final = crpi_shrunk).
- Qualification (>=120 balls, >=10 matches).
"""

import sys
import logging
import time
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    RANDOM_SEED,
    WICKET_VALUATION_RUNS,
    MATCH_MIN_PRESSURE_BALLS_BATTER,
    MATCH_MIN_PRESSURE_BALLS_BOWLER,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("model_c_bootstrap")

OUTPUT_DIR = OUTPUTS_DIR / "final_submission" / "rankings"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def run_model_c_bootstrap(n_iterations: int = 1000, seed: int = RANDOM_SEED):
    logger.info("================================================================================")
    logger.info("CRPI v3.8 — PHASE 6.1: FULL-PIPELINE STRATIFIED BOOTSTRAP (MODEL C LOCK)")
    logger.info("================================================================================")
    logger.info(f"Iterations: {n_iterations}, Seed: {seed}, Architecture: Model C (kp=5.0, m_tier=1.00)")

    # 1. Load Primary Population Data
    input_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    if not input_path.exists():
        input_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    df = pd.read_parquet(input_path)
    logger.info(f"Loaded {len(df)} deliveries across {df['match_id'].nunique()} matches.")

    # 2. Extract match metadata and build strata
    match_meta = df[['match_id', 'season', 'comp_tier']].drop_duplicates().set_index('match_id')
    strata_matches = {}
    for mid, row in match_meta.iterrows():
        key = (row['season'], row['comp_tier'])
        if key not in strata_matches:
            strata_matches[key] = []
        strata_matches[key].append(mid)

    # 3. Pre-process Batting Deliveries
    b_df = df[df['striker_id'].notna()].copy()
    w_wkt = WICKET_VALUATION_RUNS
    exp_runs_bat = b_df['expected_batter_runs'].fillna(0.0) if 'expected_batter_runs' in b_df.columns else b_df['expected_runs']
    b_df['batting_added_delivery'] = (
        (b_df['batter_runs'] - exp_runs_bat) -
        w_wkt * (b_df['is_batter_out_int'] - b_df['expected_batter_out'])
    )
    player_bat_roles = b_df.groupby('striker_id')['batter_role'].last().to_dict()
    player_bat_names = b_df.groupby('striker_id')['striker_name'].last().to_dict()

    b_faced = b_df[b_df['is_batter_ball_faced']].copy()
    b_faced['role'] = b_faced['striker_id'].map(player_bat_roles).fillna('Middle Order')
    is_finisher_or_lower = b_faced['role'].isin(['Finisher', 'Lower/Tail'])
    cond_finisher = b_faced['pressure_percentile'] < 70.0 if 'pressure_percentile' in b_faced.columns else ~b_faced['is_high_pressure']
    cond_top_mid = b_faced['pressure_percentile'] < 30.0 if 'pressure_percentile' in b_faced.columns else b_faced['is_low_pressure']
    b_faced['is_resilience_base'] = np.where(is_finisher_or_lower, cond_finisher, cond_top_mid)

    hp_b = b_df[b_df['is_high_pressure']].copy()
    hp_faced = hp_b[hp_b['is_batter_ball_faced']].copy()

    # Pre-aggregate match-level records for batting
    bat_match_hp = hp_faced.groupby(['match_id', 'striker_id']).agg(
        hp_balls=('batter_balls_faced', 'sum'),
        hp_runs=('batter_runs', 'sum'),
        hp_outs=('is_batter_out_int', 'sum'),
        hp_added=('batting_added_delivery', 'sum'),
    ).reset_index()

    base_faced = b_faced[b_faced['is_resilience_base']].copy()
    bat_match_base = base_faced.groupby(['match_id', 'striker_id']).agg(
        base_balls=('batter_balls_faced', 'sum'),
        base_runs=('batter_runs', 'sum'),
    ).reset_index()

    # 4. Pre-process Bowling Deliveries
    bw_df = df[df['bowler_id'].notna()].copy()
    is_neutral_extra = bw_df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])
    exp_runs_bowl = bw_df['expected_bowler_runs'].fillna(0.0) if 'expected_bowler_runs' in bw_df.columns else bw_df['expected_runs']
    bw_df['bowling_prevented_delivery'] = np.where(
        is_neutral_extra,
        0.0,
        (exp_runs_bowl - bw_df['bowler_runs_conceded']) + w_wkt * (bw_df['is_bowler_wkt_int'] - bw_df['expected_bowler_wkt'])
    )
    bw_df['is_direct_impact'] = bw_df['is_legal'] & (~is_neutral_extra)
    bw_df['is_direct_impact_int'] = bw_df['is_direct_impact'].astype(int)

    player_bowl_roles = bw_df.groupby('bowler_id')['bowler_role'].last().to_dict()
    player_bowl_names = bw_df.groupby('bowler_id')['bowler_name'].last().to_dict()

    bw_legal = bw_df[bw_df['is_legal']].copy()
    bw_legal['role'] = bw_legal['bowler_id'].map(player_bowl_roles).fillna('Middle Specialist')
    is_death_spec = bw_legal['role'] == 'Death Specialist'
    cond_death = bw_legal['pressure_percentile'] < 70.0 if 'pressure_percentile' in bw_legal.columns else ~bw_legal['is_high_pressure']
    cond_other = bw_legal['pressure_percentile'] < 30.0 if 'pressure_percentile' in bw_legal.columns else bw_legal['is_low_pressure']
    bw_legal['is_resilience_base'] = np.where(is_death_spec, cond_death, cond_other)

    hp_bw = bw_df[bw_df['is_high_pressure']].copy()

    bowl_match_hp = hp_bw.groupby(['match_id', 'bowler_id']).agg(
        hp_balls=('is_legal_int', 'sum'),
        hp_impact_balls=('is_direct_impact_int', 'sum'),
        hp_runs_conceded=('bowler_runs_conceded', 'sum'),
        hp_wickets=('is_bowler_wkt_int', 'sum'),
        hp_prevented=('bowling_prevented_delivery', 'sum'),
    ).reset_index()

    base_bw_legal = bw_legal[bw_legal['is_resilience_base']].copy()
    bowl_match_base = base_bw_legal.groupby(['match_id', 'bowler_id']).agg(
        base_balls=('is_legal_int', 'sum'),
        base_runs_conceded=('bowler_runs_conceded', 'sum'),
    ).reset_index()

    # Pre-index match dictionaries
    bat_hp_by_match = {mid: g for mid, g in bat_match_hp.groupby('match_id')}
    bat_base_by_match = {mid: g for mid, g in bat_match_base.groupby('match_id')}
    bowl_hp_by_match = {mid: g for mid, g in bowl_match_hp.groupby('match_id')}
    bowl_base_by_match = {mid: g for mid, g in bowl_match_base.groupby('match_id')}

    # Reference qualified player IDs from Model C
    bat_c_full = pd.read_csv(OUTPUT_DIR / "final_model_c_batters_full.csv")
    bowl_c_full = pd.read_csv(OUTPUT_DIR / "final_model_c_bowlers_full.csv")

    qual_bat_pids = bat_c_full[bat_c_full['is_qualified']]['player_id'].tolist()
    qual_bowl_pids = bowl_c_full[bowl_c_full['is_qualified']]['player_id'].tolist()

    bat_ranks_history = {pid: [] for pid in qual_bat_pids}
    bowl_ranks_history = {pid: [] for pid in qual_bowl_pids}
    bat_scores_history = {pid: [] for pid in qual_bat_pids}
    bowl_scores_history = {pid: [] for pid in qual_bowl_pids}

    # Pre-index player matches with >= min balls for fast MAD calculation
    bat_match_hp_qual = bat_match_hp[bat_match_hp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BATTER].copy()
    bat_match_hp_qual['rate'] = (bat_match_hp_qual['hp_added'] / np.maximum(1, bat_match_hp_qual['hp_balls'])) * 100.0
    bat_qual_by_match = {mid: g[['striker_id', 'rate']].values for mid, g in bat_match_hp_qual.groupby('match_id')}

    bowl_match_hp_qual = bowl_match_hp[bowl_match_hp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BOWLER].copy()
    bowl_match_hp_qual['rate'] = (bowl_match_hp_qual['hp_prevented'] / np.maximum(1, bowl_match_hp_qual['hp_impact_balls'])) * 100.0
    bowl_qual_by_match = {mid: g[['bowler_id', 'rate']].values for mid, g in bowl_match_hp_qual.groupby('match_id')}

    logger.info("Starting 1,000 replicate block bootstrap loop under Model C...")
    np.random.seed(seed)
    t0 = time.time()

    for rep in range(n_iterations):
        if (rep + 1) % 200 == 0:
            logger.info(f"Replicate {rep + 1} / {n_iterations} ({time.time() - t0:.1f}s elapsed)...")

        # 1. Stratified match resampling
        sampled_mids = []
        for key, mids in strata_matches.items():
            draw = np.random.choice(mids, size=len(mids), replace=True)
            sampled_mids.extend(draw)

        # 2. Resample Batting
        rep_bat_hp_list = [bat_hp_by_match[m] for m in sampled_mids if m in bat_hp_by_match]
        rep_bat_base_list = [bat_base_by_match[m] for m in sampled_mids if m in bat_base_by_match]

        if rep_bat_hp_list:
            rep_bhp = pd.concat(rep_bat_hp_list, ignore_index=True)
            rep_bbase = pd.concat(rep_bat_base_list, ignore_index=True) if rep_bat_base_list else pd.DataFrame()

            p_bhp = rep_bhp.groupby('striker_id').agg(
                hp_balls=('hp_balls', 'sum'),
                hp_runs=('hp_runs', 'sum'),
                hp_outs=('hp_outs', 'sum'),
                hp_added=('hp_added', 'sum'),
                hp_matches=('match_id', 'count'),
            )
            p_bbase = rep_bbase.groupby('striker_id').agg(
                base_balls=('base_balls', 'sum'),
                base_runs=('base_runs', 'sum')
            ) if len(rep_bbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs'])

            p_bat = p_bhp.join(p_bbase, how='left').fillna(0)
            p_bat['role'] = p_bat.index.map(player_bat_roles).fillna('Middle Order')

            p_bat['impact_rate'] = (p_bat['hp_added'] / np.maximum(1, p_bat['hp_balls'])) * 100.0
            p_bat['hp_sr'] = (p_bat['hp_runs'] / np.maximum(1, p_bat['hp_balls'])) * 100.0
            p_bat['base_sr_raw'] = (p_bat['base_runs'] / np.maximum(1, p_bat['base_balls'])) * 100.0

            role_base_sr = (p_bat.groupby('role')['base_runs'].sum() / np.maximum(1, p_bat.groupby('role')['base_balls'].sum()) * 100.0).to_dict()
            p_bat['role_base_sr'] = p_bat['role'].map(role_base_sr).fillna(130.0)
            p_bat['base_sr_adj'] = np.where(
                p_bat['base_balls'] >= 20,
                p_bat['base_sr_raw'],
                (p_bat['base_balls'] * p_bat['base_sr_raw'] + 15.0 * p_bat['role_base_sr']) / (p_bat['base_balls'] + 15.0)
            )
            p_bat['delta_sr'] = p_bat['hp_sr'] - p_bat['base_sr_adj']
            role_delta_means = p_bat[p_bat['hp_balls'] >= 30].groupby('role')['delta_sr'].mean().to_dict()
            p_bat['role_mean_delta'] = p_bat['role'].map(role_delta_means).fillna(0.0)
            p_bat['resilience'] = p_bat['delta_sr'] - p_bat['role_mean_delta']

            # Match MAD in this replicate
            rep_bat_rates = {}
            for m in sampled_mids:
                if m in bat_qual_by_match:
                    for row in bat_qual_by_match[m]:
                        pid, r = int(row[0]), row[1]
                        if pid not in rep_bat_rates:
                            rep_bat_rates[pid] = []
                        rep_bat_rates[pid].append(r)

            mad_dict = {}
            for pid, vals in rep_bat_rates.items():
                if len(vals) >= 3:
                    med = np.median(vals)
                    mad_dict[pid] = float(np.median(np.abs(vals - med)))

            global_med_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 25.0
            p_bat['mad'] = [mad_dict.get(pid, global_med_mad) for pid in p_bat.index]

            # Role standardization
            ref_pop = p_bat[p_bat['hp_balls'] >= 50]
            if len(ref_pop) < 5:
                ref_pop = p_bat
            g_imp_m, g_imp_s = float(ref_pop['impact_rate'].mean()), float(ref_pop['impact_rate'].std()) or 1.0
            g_res_m, g_res_s = float(ref_pop['resilience'].mean()), float(ref_pop['resilience'].std()) or 1.0
            g_mad_m, g_mad_s = float(ref_pop['mad'].mean()), float(ref_pop['mad'].std()) or 1.0

            z_imp = (p_bat['impact_rate'] - g_imp_m) / g_imp_s
            z_res = (p_bat['resilience'] - g_res_m) / g_res_s
            z_mad = (p_bat['mad'] - g_mad_m) / g_mad_s
            p_bat['crpi_raw'] = 0.60 * z_imp + 0.20 * z_res - 0.20 * z_mad

            # MODEL C: Dynamic Shrinkage (kp=5.0) and NO TIER MULTIPLIER (m_tier = 1.00)
            p_bat['shrinkage_weight'] = p_bat['hp_matches'] / (p_bat['hp_matches'] + 5.0)
            p_bat['crpi_final'] = p_bat['shrinkage_weight'] * p_bat['crpi_raw']  # Pure Model C
            p_bat['crpi_score'] = np.clip(50.0 + 10.0 * p_bat['crpi_final'], 0.0, 100.0)

            # Qualification & Rank
            is_qual = (p_bat['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BATTER) & (p_bat['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BATTER)
            p_qual = p_bat[is_qual].sort_values('crpi_final', ascending=False)
            p_qual['rep_rank'] = range(1, len(p_qual) + 1)
            rank_map = p_qual['rep_rank'].to_dict()
            score_map = p_qual['crpi_score'].to_dict()

            n_qual_rep = len(p_qual)
            for pid in qual_bat_pids:
                if pid in rank_map:
                    bat_ranks_history[pid].append(rank_map[pid])
                    bat_scores_history[pid].append(score_map[pid])
                else:
                    bat_ranks_history[pid].append(n_qual_rep + 1)
                    bat_scores_history[pid].append(50.0)

        # 3. Resample Bowling
        rep_bowl_hp_list = [bowl_hp_by_match[m] for m in sampled_mids if m in bowl_hp_by_match]
        rep_bowl_base_list = [bowl_base_by_match[m] for m in sampled_mids if m in bowl_base_by_match]

        if rep_bowl_hp_list:
            rep_bwhp = pd.concat(rep_bowl_hp_list, ignore_index=True)
            rep_bwbase = pd.concat(rep_bowl_base_list, ignore_index=True) if rep_bowl_base_list else pd.DataFrame()

            p_bwhp = rep_bwhp.groupby('bowler_id').agg(
                hp_balls=('hp_balls', 'sum'),
                hp_impact_balls=('hp_impact_balls', 'sum'),
                hp_runs_conceded=('hp_runs_conceded', 'sum'),
                hp_wickets=('hp_wickets', 'sum'),
                hp_prevented=('hp_prevented', 'sum'),
                hp_matches=('match_id', 'count'),
            )
            p_bwbase = rep_bwbase.groupby('bowler_id').agg(
                base_balls=('base_balls', 'sum'),
                base_runs_conceded=('base_runs_conceded', 'sum')
            ) if len(rep_bwbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs_conceded'])

            p_bowl = p_bwhp.join(p_bwbase, how='left').fillna(0)
            p_bowl['role'] = p_bowl.index.map(player_bowl_roles).fillna('Middle Specialist')

            p_bowl['impact_rate'] = (p_bowl['hp_prevented'] / np.maximum(1, p_bowl['hp_impact_balls'])) * 100.0
            p_bowl['hp_econ'] = (p_bowl['hp_runs_conceded'] / np.maximum(1, p_bowl['hp_balls'])) * 6.0
            p_bowl['base_econ_raw'] = (p_bowl['base_runs_conceded'] / np.maximum(1, p_bowl['base_balls'])) * 6.0

            role_base_econ = (p_bowl.groupby('role')['base_runs_conceded'].sum() / np.maximum(1, p_bowl.groupby('role')['base_balls'].sum()) * 6.0).to_dict()
            p_bowl['role_base_econ'] = p_bowl['role'].map(role_base_econ).fillna(8.0)
            p_bowl['base_econ_adj'] = np.where(
                p_bowl['base_balls'] >= 20,
                p_bowl['base_econ_raw'],
                (p_bowl['base_balls'] * p_bowl['base_econ_raw'] + 15.0 * p_bowl['role_base_econ']) / (p_bowl['base_balls'] + 15.0)
            )
            p_bowl['delta_econ'] = p_bowl['base_econ_adj'] - p_bowl['hp_econ']
            role_delta_econ_means = p_bowl[p_bowl['hp_balls'] >= 30].groupby('role')['delta_econ'].mean().to_dict()
            p_bowl['role_mean_delta'] = p_bowl['role'].map(role_delta_econ_means).fillna(0.0)
            p_bowl['resilience'] = p_bowl['delta_econ'] - p_bowl['role_mean_delta']

            # Match MAD in this replicate
            rep_bowl_rates = {}
            for m in sampled_mids:
                if m in bowl_qual_by_match:
                    for row in bowl_qual_by_match[m]:
                        pid, r = int(row[0]), row[1]
                        if pid not in rep_bowl_rates:
                            rep_bowl_rates[pid] = []
                        rep_bowl_rates[pid].append(r)

            mad_dict_bowl = {}
            for pid, vals in rep_bowl_rates.items():
                if len(vals) >= 3:
                    med = np.median(vals)
                    mad_dict_bowl[pid] = float(np.median(np.abs(vals - med)))

            global_med_mad_bowl = float(np.median(list(mad_dict_bowl.values()))) if len(mad_dict_bowl) > 0 else 30.0
            p_bowl['mad'] = [mad_dict_bowl.get(pid, global_med_mad_bowl) for pid in p_bowl.index]

            ref_pop_b = p_bowl[p_bowl['hp_balls'] >= 50]
            if len(ref_pop_b) < 5:
                ref_pop_b = p_bowl
            gb_imp_m, gb_imp_s = float(ref_pop_b['impact_rate'].mean()), float(ref_pop_b['impact_rate'].std()) or 1.0
            gb_res_m, gb_res_s = float(ref_pop_b['resilience'].mean()), float(ref_pop_b['resilience'].std()) or 1.0
            gb_mad_m, gb_mad_s = float(ref_pop_b['mad'].mean()), float(ref_pop_b['mad'].std()) or 1.0

            zb_imp = (p_bowl['impact_rate'] - gb_imp_m) / gb_imp_s
            zb_res = (p_bowl['resilience'] - gb_res_m) / gb_res_s
            zb_mad = (p_bowl['mad'] - gb_mad_m) / gb_mad_s
            p_bowl['crpi_raw'] = 0.60 * zb_imp + 0.20 * zb_res - 0.20 * zb_mad

            # MODEL C: Dynamic Shrinkage (kp=5.0) and NO TIER MULTIPLIER (m_tier = 1.00)
            p_bowl['shrinkage_weight'] = p_bowl['hp_matches'] / (p_bowl['hp_matches'] + 5.0)
            p_bowl['crpi_final'] = p_bowl['shrinkage_weight'] * p_bowl['crpi_raw']  # Pure Model C
            p_bowl['crpi_score'] = np.clip(50.0 + 10.0 * p_bowl['crpi_final'], 0.0, 100.0)

            is_qual_b = (p_bowl['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BOWLER) & (p_bowl['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BOWLER)
            p_qual_b = p_bowl[is_qual_b].sort_values('crpi_final', ascending=False)
            p_qual_b['rep_rank'] = range(1, len(p_qual_b) + 1)
            rank_map_b = p_qual_b['rep_rank'].to_dict()
            score_map_b = p_qual_b['crpi_score'].to_dict()

            n_qual_rep_b = len(p_qual_b)
            for pid in qual_bowl_pids:
                if pid in rank_map_b:
                    bowl_ranks_history[pid].append(rank_map_b[pid])
                    bowl_scores_history[pid].append(score_map_b[pid])
                else:
                    bowl_ranks_history[pid].append(n_qual_rep_b + 1)
                    bowl_scores_history[pid].append(50.0)

    logger.info(f"Completed 1,000 Model C bootstrap iterations in {time.time() - t0:.1f}s.")

    # 5. Summarize Bootstrap Uncertainty Statistics for Model C
    def build_summary(pids, ranks_hist, scores_hist, names, roles, candidate_df, discipline):
        rows = []
        for pid in pids:
            ranks = ranks_hist[pid]
            scores = scores_hist[pid]
            c_row = candidate_df[candidate_df['player_id'] == pid].iloc[0]

            rows.append({
                'player_id': pid,
                'player_name': names.get(pid, c_row.get('player_name', str(pid))),
                'role': roles.get(pid, c_row.get('role', 'Unknown')),
                'base_rank': int(c_row['qualified_rank']),
                'base_score': float(c_row['crpi_score']),
                'mean_rank': float(np.mean(ranks)),
                'median_rank': float(np.median(ranks)),
                'std_rank': float(np.std(ranks)),
                'rank_ci_90_low': float(np.percentile(ranks, 5.0)),
                'rank_ci_90_high': float(np.percentile(ranks, 95.0)),
                'rank_ci_95_low': float(np.percentile(ranks, 2.5)),
                'rank_ci_95_high': float(np.percentile(ranks, 97.5)),
                'mean_score': float(np.mean(scores)),
                'std_score': float(np.std(scores)),
                'top10_retention_prob': float(np.mean([1 if r <= 10 else 0 for r in ranks])),
                'discipline': discipline
            })
        return pd.DataFrame(rows).sort_values('base_rank')

    boot_bat = build_summary(qual_bat_pids, bat_ranks_history, bat_scores_history, player_bat_names, player_bat_roles, bat_c_full, 'Batting')
    boot_bowl = build_summary(qual_bowl_pids, bowl_ranks_history, bowl_scores_history, player_bowl_names, player_bowl_roles, bowl_c_full, 'Bowling')

    # Save reconciled Model C bootstrap tables
    boot_bat.to_csv(OUTPUT_DIR / "phase6_1_model_c_bootstrap_batters.csv", index=False)
    boot_bowl.to_csv(OUTPUT_DIR / "phase6_1_model_c_bootstrap_bowlers.csv", index=False)

    boot_top10_all = pd.concat([boot_bat.head(10), boot_bowl.head(10)], ignore_index=True)
    boot_top10_all.to_csv(OUTPUT_DIR / "phase6_1_player_uncertainty_profiles_model_c.csv", index=False)

    logger.info("Exported reconciled Model C bootstrap outputs.")
    return boot_bat, boot_bowl, boot_top10_all


if __name__ == "__main__":
    run_model_c_bootstrap()
