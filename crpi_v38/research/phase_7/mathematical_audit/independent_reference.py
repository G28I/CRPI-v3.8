"""
independent_reference.py
CRPI v3.8 — Clean-Room Independent Mathematical Reference Implementation.

Written strictly from mathematical specifications without importing production modules
(crpi_v38.src.*) so numerical parity, defect exposure, and edge-case behavior can be
verified independently.
"""

from collections import defaultdict
import math
from typing import Dict, List, Tuple, Any, Optional


def ref_population_or_sample_std(values: List[float], ddof: int = 1) -> float:
    """Exact variance/std with specified ddof (pandas default is ddof=1)."""
    n = len(values)
    if n <= ddof:
        return 0.0
    mu = sum(values) / n
    var = sum((x - mu) ** 2 for x in values) / (n - ddof)
    return math.sqrt(var)


def ref_median(values: List[float]) -> float:
    s = sorted(values)
    n = len(s)
    if n == 0:
        raise ValueError("Cannot compute median of empty sequence")
    mid = n // 2
    if n % 2 == 1:
        return float(s[mid])
    return 0.5 * (s[mid - 1] + s[mid])


def ref_mad(values: List[float]) -> float:
    """Raw (unscaled) Median Absolute Deviation about the median: median(|x_i - med(x)|)."""
    med = ref_median(values)
    devs = [abs(x - med) for x in values]
    return ref_median(devs)


def ref_cricket_delivery_accounting(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Independent scalar cricket accounting from first principles.
    Matches ICC/BCCI playing conditions and CRPI Model B neutral-extras specification.
    """
    et = row.get("extras_type", None)
    if isinstance(et, float) and math.isnan(et):
        et = None

    runs = int(row.get("runs", 0) or 0)
    e1 = int(row.get("extras1_runs", 0) or 0)
    e2 = int(row.get("extras_2_runs", 0) or 0)
    is_wkt = bool(row.get("is_wicket", False))
    d_type = row.get("dismissal_type", None)
    if isinstance(d_type, float) and math.isnan(d_type):
        d_type = None

    is_legal = et not in ("wide", "Overstep", "other")
    is_batter_faced = et != "wide"
    total_delivery_runs = runs + e1 + e2

    if et == "wide":
        bowler_runs = e1 + e2
    elif et in ("Overstep", "other"):
        # e1 is the 1-run no-ball penalty; runs is off the bat; e2 is byes/legbyes off the no-ball
        bowler_runs = runs + e1
    elif et in ("byes", "legbyes", "Penalty"):
        bowler_runs = 0
    else:
        bowler_runs = runs

    is_neutral_extra = et in ("byes", "legbyes", "Penalty")
    is_direct_impact = is_legal and (not is_neutral_extra)
    is_batter_out = is_wkt and (row.get("dismissed_player_id") == row.get("striker_id"))
    is_bowler_wkt = is_wkt and (d_type in ("Caught", "Bowled", "LBW", "Stump", "Hit Wicket"))

    return {
        "is_legal": is_legal,
        "is_batter_faced": is_batter_faced,
        "total_delivery_runs": total_delivery_runs,
        "batter_runs": runs,
        "bowler_chargeable_runs": bowler_runs,
        "is_neutral_extra": is_neutral_extra,
        "is_direct_impact": is_direct_impact,
        "is_batter_out": is_batter_out,
        "is_bowler_wicket": is_bowler_wkt,
    }


def ref_hierarchical_smoothed_lookup(
    ref_records: List[Tuple[str, int, str, str, float]],
    smoothing_k: int = 30,
    default_fallback: float = 1.3,
) -> Dict[str, Dict[Tuple, float]]:
    """
    Independent scalar implementation of 4-level hierarchical empirical Bayes parent-mean smoothing.
    Each tuple in ref_records: (comp_tier, innings, phase, resource_state, value)
    """
    sums_l0, cnts_l0 = defaultdict(float), defaultdict(int)
    sums_l1, cnts_l1 = defaultdict(float), defaultdict(int)
    sums_l2, cnts_l2 = defaultdict(float), defaultdict(int)
    sums_l3, cnts_l3 = defaultdict(float), defaultdict(int)

    for tier, inn, phase, rs, val in ref_records:
        sums_l0[phase] += val
        cnts_l0[phase] += 1
        sums_l1[(tier, phase)] += val
        cnts_l1[(tier, phase)] += 1
        sums_l2[(tier, inn, phase)] += val
        cnts_l2[(tier, inn, phase)] += 1
        sums_l3[(tier, inn, phase, rs)] += val
        cnts_l3[(tier, inn, phase, rs)] += 1

    l0 = {k: sums_l0[k] / cnts_l0[k] for k in sums_l0}
    l1 = {}
    for (t, p), s in sums_l1.items():
        parent = l0[p]
        l1[(t, p)] = (s + smoothing_k * parent) / (cnts_l1[(t, p)] + smoothing_k)

    l2 = {}
    for (t, i, p), s in sums_l2.items():
        parent = l1.get((t, p), l0.get(p, default_fallback))
        l2[(t, i, p)] = (s + smoothing_k * parent) / (cnts_l2[(t, i, p)] + smoothing_k)

    l3 = {}
    for (t, i, p, rs), s in sums_l3.items():
        parent = l2.get((t, i, p), l1.get((t, p), l0.get(p, default_fallback)))
        l3[(t, i, p, rs)] = (s + smoothing_k * parent) / (cnts_l3[(t, i, p, rs)] + smoothing_k)

    return {"l0": l0, "l1": l1, "l2": l2, "l3": l3}


def ref_score_crpi_from_deliveries(
    deliveries: List[Dict[str, Any]],
    discipline: str,
    weights: Tuple[float, float, float] = (0.60, 0.20, 0.20),
    kp: float = 5.0,
    min_balls_qualify: int = 120,
    min_matches_qualify: int = 10,
    resilience_smoothing_k: float = 15.0,
    resilience_min_balls: int = 20,
    use_tier_multiplier: bool = False,
    use_shrinkage: bool = True,
    wicket_valuation: float = 10.0,
) -> Dict[Any, Dict[str, Any]]:
    """
    Completely independent scalar clean-room CRPI scorer directly following Equations (1)-(10).
    Supports both discipline='batting' and discipline='bowling'.
    """
    tier_mult_map = {"IPL": 1.00, "T20I": 0.95, "Emerging": 0.85}
    is_bat = discipline == "batting"
    pid_key = "striker_id" if is_bat else "bowler_id"
    role_key = "batter_role" if is_bat else "bowler_role"
    default_role = "Middle Order" if is_bat else "Middle Specialist"
    match_min_mad_balls = 5 if is_bat else 6

    player_role: Dict[Any, str] = {}
    player_name: Dict[Any, str] = {}
    name_key = "striker_name" if is_bat else "bowler_name"

    hp_balls = defaultdict(int)
    hp_impact_balls = defaultdict(int)
    hp_runs = defaultdict(float)
    hp_added_or_prev = defaultdict(float)
    hp_matches = defaultdict(set)
    hp_tier_sum = defaultdict(float)
    base_balls = defaultdict(int)
    base_runs = defaultdict(float)
    role_base_balls = defaultdict(int)
    role_base_runs = defaultdict(float)
    match_hp_balls = defaultdict(int)
    match_hp_imp_balls = defaultdict(int)
    match_hp_added = defaultdict(float)

    all_pids = set()
    # First pass for roles (mirrors groupby.last())
    for row in deliveries:
        pid = row.get(pid_key)
        if pid is None or (isinstance(pid, float) and math.isnan(pid)):
            continue
        all_pids.add(pid)
        if row.get(role_key) is not None:
            player_role[pid] = row[role_key]
        if row.get(name_key) is not None:
            player_name[pid] = str(row[name_key])

    for pid in all_pids:
        if pid not in player_role:
            player_role[pid] = default_role

    for row in deliveries:
        pid = row.get(pid_key)
        if pid is None or (isinstance(pid, float) and math.isnan(pid)):
            continue
        role = player_role[pid]
        mid = row["match_id"]
        tier = row.get("comp_tier", "IPL")
        tier_w = tier_mult_map.get(tier, 0.85)
        is_hp = bool(row["is_high_pressure"])

        # Pressure baseline cutoff
        p_idx = row.get("pressure_index", row.get("pressure_percentile"))
        if is_bat:
            faced = bool(row["is_batter_ball_faced"])
            is_fin = role in ("Finisher", "Lower/Tail")
            exp_r = float(row.get("expected_batter_runs", row.get("expected_runs", 0.0)) or 0.0)
            exp_o = float(row.get("expected_batter_out", 0.0) or 0.0)
            runs_v = float(row["batter_runs"])
            out_v = float(row["is_batter_out_int"])
            val_deliv = ((runs_v - exp_r) - wicket_valuation * (out_v - exp_o)) if faced else 0.0

            if is_hp and faced:
                n_b = int(row.get("batter_balls_faced", 1))
                hp_balls[pid] += n_b
                hp_impact_balls[pid] += n_b
                hp_runs[pid] += runs_v
                hp_added_or_prev[pid] += val_deliv
                hp_matches[pid].add(mid)
                hp_tier_sum[pid] += tier_w
                match_hp_balls[(pid, mid)] += n_b
                match_hp_added[(pid, mid)] += val_deliv

            if faced:
                is_base = (p_idx < 70.0) if is_fin else (p_idx < 30.0)
                if is_base:
                    n_b = int(row.get("batter_balls_faced", 1))
                    base_balls[pid] += n_b
                    base_runs[pid] += runs_v
                    role_base_balls[role] += n_b
                    role_base_runs[role] += runs_v
        else:
            legal = bool(row["is_legal"])
            et = row.get("extras_type")
            neutral = et in ("byes", "legbyes", "Penalty")
            exp_r = float(row.get("expected_bowler_runs", row.get("expected_runs", 0.0)) or 0.0)
            exp_o = float(row.get("expected_bowler_wkt", 0.0) or 0.0)
            runs_v = float(row["bowler_runs_conceded"])
            out_v = float(row["is_bowler_wkt_int"])
            val_deliv = 0.0 if neutral else ((exp_r - runs_v) + wicket_valuation * (out_v - exp_o))
            is_direct = legal and (not neutral)

            if is_hp:
                n_l = 1 if legal else 0
                n_d = 1 if is_direct else 0
                hp_balls[pid] += n_l
                hp_impact_balls[pid] += n_d
                hp_runs[pid] += runs_v
                hp_added_or_prev[pid] += val_deliv
                hp_matches[pid].add(mid)
                if legal:
                    hp_tier_sum[pid] += tier_w
                match_hp_balls[(pid, mid)] += n_l
                match_hp_imp_balls[(pid, mid)] += n_d
                match_hp_added[(pid, mid)] += val_deliv

            if legal:
                is_death = role == "Death Specialist"
                is_base = (p_idx < 70.0) if is_death else (p_idx < 30.0)
                if is_base:
                    base_balls[pid] += 1
                    base_runs[pid] += runs_v
                    role_base_balls[role] += 1
                    role_base_runs[role] += runs_v

    scale_rate = 100.0 if is_bat else 6.0
    default_role_base = 125.0 if is_bat else 8.0
    role_base_metric = {
        r: (role_base_runs[r] / max(1, role_base_balls[r])) * scale_rate
        for r in set(player_role.values())
        if role_base_balls[r] > 0
    }

    metrics: Dict[Any, Dict[str, Any]] = {}
    for pid in sorted(all_pids):
        role = player_role[pid]
        hb = hp_balls[pid]
        ib = hp_impact_balls[pid]
        hm = len(hp_matches[pid])
        imp_rate = (hp_added_or_prev[pid] / ib) * 100.0 if ib > 0 else 0.0
        hp_rate = (hp_runs[pid] / hb) * scale_rate if hb > 0 else 0.0
        bb = base_balls[pid]
        base_raw = (base_runs[pid] / bb) * scale_rate if bb > 0 else 0.0
        r_base = role_base_metric.get(role, default_role_base)
        if bb >= resilience_min_balls:
            base_adj = base_raw
        elif bb > 0:
            base_adj = (bb * base_raw + resilience_smoothing_k * r_base) / (bb + resilience_smoothing_k)
        else:
            base_adj = r_base
        delta_metric = (hp_rate - base_adj) if is_bat else (base_adj - hp_rate)
        metrics[pid] = {
            "player_id": pid,
            "player_name": player_name.get(pid, str(pid)),
            "role": role,
            "hp_balls": hb,
            "hp_impact_balls": ib,
            "hp_matches": hm,
            "impact_rate": imp_rate,
            "delta_metric": delta_metric,
            "base_adj": base_adj,
        }

    # Role peer mean delta across players with hp_balls >= 30
    for role in set(player_role.values()):
        robust = [m["delta_metric"] for m in metrics.values() if m["role"] == role and m["hp_balls"] >= 30]
        if len(robust) > 0:
            rm = sum(robust) / len(robust)
        else:
            all_r = [m["delta_metric"] for m in metrics.values() if m["role"] == role]
            rm = sum(all_r) / len(all_r) if all_r else 0.0
        for m in metrics.values():
            if m["role"] == role:
                m["resilience"] = m["delta_metric"] - rm

    # Match-level MAD
    pid_match_rates = defaultdict(list)
    for (pid, mid), n_b in match_hp_balls.items():
        if n_b >= match_min_mad_balls:
            denom = n_b if is_bat else max(1, match_hp_imp_balls[(pid, mid)])
            pid_match_rates[pid].append((match_hp_added[(pid, mid)] / denom) * 100.0)

    mad_exact = {}
    for pid, rates in pid_match_rates.items():
        if len(rates) >= 3:
            mad_exact[pid] = ref_mad(rates)

    all_mads = list(mad_exact.values())
    global_med_mad = ref_median(all_mads) if all_mads else 25.0
    role_med_mad = {}
    for role in set(player_role.values()):
        rmads = [mad_exact[pid] for pid, m in metrics.items() if m["role"] == role and pid in mad_exact]
        role_med_mad[role] = ref_median(rmads) if rmads else 25.0

    for pid, m in metrics.items():
        m["mad"] = mad_exact[pid] if pid in mad_exact else role_med_mad.get(m["role"], global_med_mad)
        m["is_qualified"] = (m["hp_balls"] >= min_balls_qualify) and (m["hp_matches"] >= min_matches_qualify)

    # Role standardization
    ref_pids = [pid for pid, m in metrics.items() if m["hp_balls"] >= 50]
    if len(ref_pids) < 5:
        ref_pids = [pid for pid, m in metrics.items() if m["hp_balls"] >= 10]
    if not ref_pids:
        ref_pids = list(metrics.keys())

    def stats_for(pids):
        imps = [metrics[p]["impact_rate"] for p in pids]
        ress = [metrics[p]["resilience"] for p in pids]
        mads = [metrics[p]["mad"] for p in pids]
        return (
            sum(imps) / len(imps),
            ref_population_or_sample_std(imps, ddof=1) or 1.0,
            sum(ress) / len(ress),
            ref_population_or_sample_std(ress, ddof=1) or 1.0,
            sum(mads) / len(mads),
            ref_population_or_sample_std(mads, ddof=1) or 1.0,
        )

    g_stats = stats_for(ref_pids)
    role_stats = {}
    for role in set(player_role.values()):
        rp = [p for p in ref_pids if metrics[p]["role"] == role]
        if len(rp) >= 3:
            im, isd, rm, rsd, mm, msd = stats_for(rp)
            role_stats[role] = (
                im, isd if isd > 1e-4 else g_stats[1],
                rm, rsd if rsd > 1e-4 else g_stats[3],
                mm, msd if msd > 1e-4 else g_stats[5],
            )
        else:
            role_stats[role] = g_stats

    w_imp, w_res, w_mad = weights
    for pid, m in metrics.items():
        im, isd, rm, rsd, mm, msd = role_stats[m["role"]]
        zi = (m["impact_rate"] - im) / isd
        zr = (m["resilience"] - rm) / rsd
        zm = (m["mad"] - mm) / msd
        m["z_impact"] = zi
        m["z_resilience"] = zr
        m["z_mad"] = zm
        m["crpi_raw"] = w_imp * zi + w_res * zr - w_mad * zm

    raw_ref_pids = [p for p, m in metrics.items() if m["hp_balls"] >= 50]
    if len(raw_ref_pids) < 5:
        raw_ref_pids = list(metrics.keys())
    global_raw_mu = sum(metrics[p]["crpi_raw"] for p in raw_ref_pids) / len(raw_ref_pids)
    role_raw_mu = {}
    for role in set(player_role.values()):
        rp = [p for p in raw_ref_pids if metrics[p]["role"] == role]
        role_raw_mu[role] = (sum(metrics[p]["crpi_raw"] for p in rp) / len(rp)) if len(rp) >= 5 else global_raw_mu

    for pid, m in metrics.items():
        mu_r = role_raw_mu[m["role"]]
        w_s = (m["hp_matches"] / (m["hp_matches"] + kp)) if use_shrinkage else 1.0
        shrunk = w_s * m["crpi_raw"] + (1.0 - w_s) * mu_r
        if use_tier_multiplier:
            t_mult = max(0.85, min(1.00, hp_tier_sum[pid] / max(1, m["hp_balls"])))
        else:
            t_mult = 1.00
        final = shrunk * t_mult
        m["role_mu_raw"] = mu_r
        m["shrinkage_weight"] = w_s
        m["crpi_shrunk"] = shrunk
        m["tier_multiplier"] = t_mult
        m["crpi_final"] = final
        m["crpi_score"] = max(0.0, min(100.0, 50.0 + 10.0 * final))

    qual_sorted = sorted(
        [m for m in metrics.values() if m["is_qualified"]],
        key=lambda x: (-x["crpi_final"], str(x["player_id"]))
    )
    for idx, m in enumerate(qual_sorted, start=1):
        m["qualified_rank"] = idx

    return metrics
