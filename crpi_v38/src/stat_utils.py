"""
stat_utils.py
Deterministic, scientifically rigorous statistical utilities for CRPI v3.8 (P7-R14 & P7-R15).

Enforces explicit handling of insufficient samples, constant vectors, missing/non-finite values,
bootstrap CI suppression when valid replicates fall below threshold, and identity-aware Top-K
membership with reproducible tie breaking.
"""

from typing import Any, Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr


def safe_spearman(x: Any, y: Any, min_samples: int = 3) -> Dict[str, Any]:
    """
    Compute Spearman rank correlation with explicit protection against insufficient samples,
    non-finite values, and constant inputs. Never fabricates 1.0 or 0.0 on undefined pairs.
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)

    if x_arr.ndim != 1 or y_arr.ndim != 1:
        raise ValueError("Expected one-dimensional inputs for safe_spearman")
    if len(x_arr) != len(y_arr):
        raise ValueError(f"Input lengths must match ({len(x_arr)} vs {len(y_arr)})")

    valid = np.isfinite(x_arr) & np.isfinite(y_arr)
    xv = x_arr[valid]
    yv = y_arr[valid]
    n = int(len(xv))

    if n == 0:
        return {"rho": np.nan, "p_value": np.nan, "n": 0, "status": "EMPTY_INPUT"}
    if n < min_samples:
        return {"rho": np.nan, "p_value": np.nan, "n": n, "status": "INSUFFICIENT_SAMPLE"}
    if np.unique(xv).size < 2:
        return {"rho": np.nan, "p_value": np.nan, "n": n, "status": "CONSTANT_REFERENCE"}
    if np.unique(yv).size < 2:
        return {"rho": np.nan, "p_value": np.nan, "n": n, "status": "CONSTANT_COMPARISON"}

    rho, p_val = spearmanr(xv, yv)
    return {
        "rho": float(rho),
        "p_value": float(p_val),
        "n": n,
        "status": "VALID",
    }


def safe_kendall(x: Any, y: Any, min_samples: int = 3) -> Dict[str, Any]:
    """Compute Kendall tau-b with identical sample and constancy safeguards as safe_spearman."""
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)

    if x_arr.ndim != 1 or y_arr.ndim != 1:
        raise ValueError("Expected one-dimensional inputs for safe_kendall")
    if len(x_arr) != len(y_arr):
        raise ValueError(f"Input lengths must match ({len(x_arr)} vs {len(y_arr)})")

    valid = np.isfinite(x_arr) & np.isfinite(y_arr)
    xv = x_arr[valid]
    yv = y_arr[valid]
    n = int(len(xv))

    if n == 0:
        return {"tau": np.nan, "p_value": np.nan, "n": 0, "status": "EMPTY_INPUT"}
    if n < min_samples:
        return {"tau": np.nan, "p_value": np.nan, "n": n, "status": "INSUFFICIENT_SAMPLE"}
    if np.unique(xv).size < 2:
        return {"tau": np.nan, "p_value": np.nan, "n": n, "status": "CONSTANT_REFERENCE"}
    if np.unique(yv).size < 2:
        return {"tau": np.nan, "p_value": np.nan, "n": n, "status": "CONSTANT_COMPARISON"}

    tau, p_val = kendalltau(xv, yv)
    return {
        "tau": float(tau),
        "p_value": float(p_val),
        "n": n,
        "status": "VALID",
    }


def safe_bootstrap_interval(
    values: Any,
    min_valid_reps: int = 20,
    lower_q: float = 2.5,
    upper_q: float = 97.5,
) -> Dict[str, Any]:
    """
    Compute percentile confidence intervals only when at least min_valid_reps finite replicates exist.
    Never computes percentiles over empty arrays or masks insufficient valid draws.
    """
    arr = np.asarray(values, dtype=float)
    total = int(arr.size)
    valid = arr[np.isfinite(arr)]
    n_valid = int(valid.size)
    n_invalid = total - n_valid

    if n_valid == 0 or n_valid < min_valid_reps:
        return {
            "low": np.nan,
            "high": np.nan,
            "valid_count": n_valid,
            "invalid_count": n_invalid,
            "status": "SUPPRESSED_INSUFFICIENT_VALID_REPS",
        }

    return {
        "low": float(np.percentile(valid, lower_q)),
        "high": float(np.percentile(valid, upper_q)),
        "valid_count": n_valid,
        "invalid_count": n_invalid,
        "status": "VALID",
    }


def top_k_player_ranking_detail(
    frame: pd.DataFrame,
    score_col: str,
    k: int = 10,
    id_col: str = "player_id",
    ascending: bool = False,
) -> Dict[str, Any]:
    """
    Compute deterministic identity-based Top-K player IDs after validating uniqueness
    and breaking exact ties strictly by sorted player_id ascending.
    """
    if id_col not in frame.columns or score_col not in frame.columns:
        raise ValueError(f"Required columns ({id_col}, {score_col}) missing from frame")
    if not frame[id_col].notna().all():
        raise ValueError(f"Null values detected in '{id_col}' during Top-K calculation")
    if not frame[id_col].is_unique:
        raise ValueError(f"Expected one record per player in '{id_col}'; duplicate identities found")

    scores_num = pd.to_numeric(frame[score_col], errors="coerce")
    valid = frame.loc[scores_num.notna() & np.isfinite(scores_num)].copy()
    valid[score_col] = scores_num.loc[valid.index]

    if len(valid) < k:
        raise ValueError(f"Insufficient unique players with valid '{score_col}': got {len(valid)}, need {k}")

    ranked = valid.sort_values(
        [score_col, id_col],
        ascending=[ascending, True],
        kind="stable",
    ).reset_index(drop=True)

    top_ids_ordered = ranked.head(k)[id_col].tolist()
    kth_score = float(ranked.iloc[k - 1][score_col])
    tie_count_at_k = int((np.isclose(ranked[score_col].to_numpy(dtype=float), kth_score, rtol=0.0, atol=1e-12)).sum())
    has_boundary_tie = bool(len(ranked) > k and np.isclose(kth_score, float(ranked.iloc[k][score_col]), rtol=0.0, atol=1e-12))

    return {
        "top_ids_set": set(top_ids_ordered),
        "top_ids_ordered": top_ids_ordered,
        "n_valid_unique": int(len(valid)),
        "has_boundary_tie": has_boundary_tie,
        "tie_count_at_cutoff_score": tie_count_at_k,
    }


def top_k_player_ids(
    frame: pd.DataFrame,
    score_col: str,
    k: int = 10,
    id_col: str = "player_id",
    ascending: bool = False,
) -> Set[Any]:
    """Return the deterministic set of Top-K player IDs for one-row-per-player frame."""
    return top_k_player_ranking_detail(
        frame=frame,
        score_col=score_col,
        k=k,
        id_col=id_col,
        ascending=ascending,
    )["top_ids_set"]
