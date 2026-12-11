#!/usr/bin/env python3
"""Phase 3: composite-score ranking for case3 KRAS-G12D candidates.

Inputs (all under <run_dir>):
  phase2_candidates.csv        (Phase-1 metrics: kd_nm, raw_permeability, ...)
  phase2_track_a/track_a_results.csv  (Boltz-2 affinity + confidence)
  phase2_gnina/gnina_results.csv      (Gnina CNN + Vina)

Output:
  phase3_final_ranking.csv     (per-candidate composite + sub-ranks)
  phase3_summary.json          (top-5 with full metric breakdown)

Routing is exclusive: a candidate is scored by Boltz-2 (<=128 heavy atoms) or
by AlphaFold3 (>128), never both. The weight scheme follows whichever track
actually produced results, and the iPTM column records which predictor it came
from so a Boltz-2 value is never reported as AlphaFold3.

  Boltz-2 track (<=128 atoms):
    KD (0.20) + permeability (0.15) + Boltz-2 affinity (0.15)
    + Boltz-2 affinity_prob (0.10) + Boltz-2 ligand-iPTM (0.10)
    + Gnina CNN (0.15) + Gnina Vina (0.15)

  AlphaFold3 track (>128 atoms):
    KD (0.25) + permeability (0.20) + AF3 iPTM (0.15)
    + Gnina CNN (0.20) + Gnina Vina (0.20)

Each metric is min-max normalized across the candidate set so the sub-scores
combine on a common 0-1 scale; lower-is-better metrics (KD, Vina and the
Boltz-2 affinity, which is log10(IC50/uM)) are inverted.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Centralized composite-score weights (single source of truth: benchmark/configs/workflows.yaml).
_HERE = Path(__file__).resolve()
for _p in [_HERE.parent, *_HERE.parents]:
    if (_p / "benchmark" / "configs" / "thresholds.py").is_file():
        if str(_p) not in sys.path:
            sys.path.insert(0, str(_p))
        break
from benchmark.configs import thresholds as cfg  # noqa: E402

WEIGHTS = dict(cfg.HELMGPT_COMPOSITE_WEIGHTS)
WEIGHTS_AF3 = dict(cfg.workflow_config("helmgpt").get("composite_weights_af3", {}))


def load_track(run: Path) -> tuple[pd.DataFrame, str, dict]:
    """Load whichever structural track produced results.

    Routing is exclusive, so exactly one of Track A (Boltz-2) and Track B
    (AlphaFold3) is expected to carry usable confidence values. Returns the
    track's results, the iPTM provenance label, and the weight scheme to use.
    """
    track_a = run / "phase2_track_a" / "track_a_results.csv"
    track_b = run / "phase2_track_b" / "track_b_results.csv"

    if track_a.is_file():
        df = pd.read_csv(track_a)
        if "conf_iptm" in df.columns and df["conf_iptm"].notna().any():
            return df, "boltz2_ligand_iptm", WEIGHTS

    if track_b.is_file():
        df = pd.read_csv(track_b)
        iptm_col = next((c for c in ("af3_iptm", "iptm") if c in df.columns), None)
        if iptm_col and df[iptm_col].notna().any():
            return df.rename(columns={iptm_col: "conf_iptm"}), "af3_iptm", WEIGHTS_AF3

    raise SystemExit(
        f"No usable structural results in {run}.\n"
        f"  Track A (Boltz-2):    {track_a} -- missing or no conf_iptm values\n"
        f"  Track B (AlphaFold3): {track_b} -- missing or no iPTM values\n"
        "Phase 3 cannot score candidates without one of these."
    )


def normalize(s: pd.Series, higher_is_better: bool = True) -> pd.Series:
    s = s.astype(float)
    lo, hi = s.min(), s.max()
    if hi == lo:
        return pd.Series([0.5] * len(s), index=s.index)
    n = (s - lo) / (hi - lo)
    return n if higher_is_better else 1.0 - n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    args = ap.parse_args()
    run = Path(args.run_dir)

    cands = pd.read_csv(run / "phase2_candidates.csv")
    track, iptm_source, weights = load_track(run)
    gnina = pd.read_csv(run / "phase2_gnina" / "gnina_results.csv")

    df = cands.merge(track, on="rank", how="left", suffixes=("", "_a"))
    df = df.merge(gnina, on="rank", how="left", suffixes=("", "_g"))
    df["iptm_source"] = iptm_source

    df["n_kd"]   = normalize(df["kd_nm"], higher_is_better=False)
    df["n_perm"] = normalize(df["raw_permeability"], higher_is_better=True)
    df["n_iptm"] = normalize(df["conf_iptm"].fillna(df["conf_iptm"].min()), higher_is_better=True)
    df["n_cnn"]  = normalize(df["cnn_affinity"].fillna(df["cnn_affinity"].min()), higher_is_better=True)
    df["n_vina"] = normalize(df["vina_affinity"].fillna(df["vina_affinity"].max()), higher_is_better=False)

    # Boltz-2 affinity terms exist only on the Boltz-2 track.
    # aff_affinity_pred_value is log10(IC50/uM): LOWER is stronger binding, so
    # it is inverted like KD and Vina, and a missing value is filled with the
    # worst (highest) observed value rather than the best.
    if "aff" in weights:
        df["n_aff"]  = normalize(df["aff_affinity_pred_value"].fillna(df["aff_affinity_pred_value"].max()), higher_is_better=False)
        df["n_prob"] = normalize(df["aff_affinity_probability_binary"].fillna(df["aff_affinity_probability_binary"].min()), higher_is_better=True)

    df["composite"] = sum(w * df[f"n_{metric}"] for metric, w in weights.items())
    df = df.sort_values("composite", ascending=False).reset_index(drop=True)
    df["final_rank"] = df.index + 1

    keep = [
        "final_rank", "rank", "helm_seqs", "smiles", "n_heavy_atoms",
        "kd_nm", "raw_permeability",
        "aff_affinity_pred_value", "aff_affinity_probability_binary",
        "conf_iptm", "iptm_source", "conf_complex_plddt",
        "cnn_affinity", "vina_affinity",
        "n_kd", "n_perm", "n_aff", "n_prob", "n_iptm", "n_cnn", "n_vina",
        "composite",
    ]
    keep = [k for k in keep if k in df.columns]
    out = run / "phase3_final_ranking.csv"
    df[keep].to_csv(out, index=False)

    top = df.head(5)
    summary = {
        "run_dir": str(run),
        "n_candidates": int(len(df)),
        "iptm_source": iptm_source,
        "weights": weights,
        "best_composite": float(df["composite"].iloc[0]),
        "top_5": [
            {
                "final_rank": int(r["final_rank"]),
                "phase1_rank": int(r["rank"]),
                "helm": r["helm_seqs"],
                "kd_nm": float(r["kd_nm"]),
                "perm": float(r["raw_permeability"]),
                "boltz_affinity": None if pd.isna(r.get("aff_affinity_pred_value")) else float(r["aff_affinity_pred_value"]),
                "boltz_prob": None if pd.isna(r.get("aff_affinity_probability_binary")) else float(r["aff_affinity_probability_binary"]),
                iptm_source: None if pd.isna(r.get("conf_iptm")) else float(r["conf_iptm"]),
                "gnina_cnn": None if pd.isna(r.get("cnn_affinity")) else float(r["cnn_affinity"]),
                "gnina_vina": None if pd.isna(r.get("vina_affinity")) else float(r["vina_affinity"]),
                "composite": float(r["composite"]),
            }
            for _, r in top.iterrows()
        ],
    }
    sum_path = run / "phase3_summary.json"
    sum_path.write_text(json.dumps(summary, indent=2))

    print(f"wrote: {out}")
    print(f"wrote: {sum_path}")
    print()
    print(f"{'rk':>3} {'kd_nm':>8} {'perm':>6} {'aff':>7} {'prob':>5} {'iPTM':>5} {'CNN':>5} {'Vina':>6} {'comp':>5}")
    for _, r in df.head(10).iterrows():
        kd  = r["kd_nm"]
        prm = r["raw_permeability"]
        af  = r.get("aff_affinity_pred_value", np.nan)
        prb = r.get("aff_affinity_probability_binary", np.nan)
        ip  = r.get("conf_iptm", np.nan)
        cn  = r.get("cnn_affinity", np.nan)
        vn  = r.get("vina_affinity", np.nan)
        cm  = r["composite"]
        print(f"{int(r['final_rank']):>3} {kd:>8.2f} {prm:>6.2f} {af:>7.3f} {prb:>5.2f} {ip:>5.2f} {cn:>5.2f} {vn:>6.2f} {cm:>5.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
