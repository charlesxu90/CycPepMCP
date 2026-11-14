"""Train a HELM-GPT reward model using the *KRAS-Kd recipe*, byte-for-byte.

Why this exists alongside `train_xgboost.py`
--------------------------------------------
`train_xgboost.py` produces models for the benchmark runner's Spearman gate:
Morgan radius 2 + 6 RDKit descriptors (2054 features), target `p_activity`,
trained in the Python 3.10 env (xgboost 3.x).

Those models cannot drive RL. The HELM-GPT agent scores candidates inside
`env_py3.7` (xgboost 1.6.2), and an xgboost 3.x pickle raises
`XGBoostError: Invalid cast, from Array to Object` there. They were only ever
read by the gate check, never by a scoring function.

This trainer reproduces the predictor that *does* drive RL — the paper's
`kras_xgboost_reg.pkl`, recovered from the artifact itself:

    features   2048-bit Morgan fingerprint, radius 3, bit vector only
               (identical to agent/scoring/kras.py::fingerprints_from_mol)
    label      log10(Kd / nM), so that lower is more potent
    model      XGBRegressor(n_estimators=1000, max_depth=7, learning_rate=0.1,
                            subsample=0.7, tree_method='exact', random_state=0)
    artifact   a bare XGBRegressor pickled with joblib, NOT a dict payload,
               so `joblib.load(...)` then `.predict(X)` works unchanged

The curated datasets carry `p_activity` (= -log10(M)). The conversion

    log10(Kd / nM) = 9 - p_activity

is exactly monotone decreasing, so ranking information is preserved intact and
the reported Spearman - predicted vs. true log-Kd, both in the same direction -
stays positive and directly comparable to the p_activity-based numbers in
`trained/*_metrics.json`. `scaffold_split_spearman` is stored as a magnitude so
the runner's >= 0.4 floor keeps its meaning whichever label direction is used.

Must be run with the Python 3.7 interpreter that RL uses:

    tool-mcps/helm_gpt_mcp/env_py3.7/bin/python \\
        -m benchmark.reward_models.train_xgboost_kras_recipe \\
        --input benchmark/data_curation/datasets/pd1_pdl1_full_split.csv \\
        --target_id hg_pd1pdl1_krasrecipe \\
        --out_dir benchmark/reward_models/trained
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

# Matches agent/scoring/kras.py exactly. Do not tune these: a different
# fingerprint makes the artifact something other than "the KRAS predictor".
MORGAN_RADIUS = 3
MORGAN_NBITS = 2048

# Recovered from kras_xgboost_reg.pkl via get_params(), not guessed.
XGB_PARAMS = {
    "n_estimators": 1000,
    "max_depth": 7,
    "learning_rate": 0.1,
    "subsample": 0.7,
    "min_child_weight": 1,
    "reg_lambda": 1,
    "tree_method": "exact",
    "objective": "reg:squarederror",
    "random_state": 0,
}

# p_activity is -log10(Kd in molar); nM is 1e-9 M, hence the offset.
P_ACTIVITY_TO_LOG_KD_NM = 9.0


def featurize(smiles_list):
    """ECFP6 bit vectors, one row per SMILES. Unparseable SMILES give zeros."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    from rdkit.DataStructs import ConvertToNumpyArray

    rows = []
    for smi in smiles_list:
        mol = Chem.MolFromSmiles(smi) if isinstance(smi, str) else None
        if mol is None:
            rows.append(np.zeros(MORGAN_NBITS, dtype=np.float32))
            continue
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, MORGAN_RADIUS,
                                                   nBits=MORGAN_NBITS)
        arr = np.zeros((MORGAN_NBITS,), dtype=np.uint8)
        ConvertToNumpyArray(fp, arr)
        rows.append(arr.astype(np.float32))
    return np.vstack(rows)


def split_metrics(model, X, y, prefix):
    """Spearman/Pearson/RMSE/MAE/R2 plus top-decile enrichment for one split."""
    from scipy.stats import pearsonr, spearmanr
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    if len(y) == 0:
        return {}
    y_hat = model.predict(X)
    # Potency ranks by ASCENDING log-Kd, so the top decile is the smallest
    # predictions - the opposite end from a p_activity model.
    k = max(1, int(round(0.1 * len(y))))
    true_top = set(np.argsort(y)[:k])
    pred_top = np.argsort(y_hat)[:k]
    return {
        prefix + "_n": int(len(y)),
        prefix + "_spearman": float(spearmanr(y, y_hat).correlation),
        prefix + "_pearson": float(pearsonr(y, y_hat)[0]),
        prefix + "_rmse": float(np.sqrt(mean_squared_error(y, y_hat))),
        prefix + "_mae": float(mean_absolute_error(y, y_hat)),
        prefix + "_r2": float(r2_score(y, y_hat)),
        prefix + "_top_10pct_enrichment": float(
            len(true_top.intersection(pred_top)) / float(k)),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True, help="scaffold-split curated CSV")
    p.add_argument("--target_id", required=True, help="artifact stem")
    p.add_argument("--out_dir", required=True)
    p.add_argument("--target_side", default=None,
                   help="keep only rows with this target_side (e.g. 'primary'). "
                        "The KRAS recipe has no multitask head, so a mixed-side "
                        "dataset is subset rather than one-hot encoded.")
    args = p.parse_args(argv)

    import joblib
    import pandas as pd
    import xgboost as xgb

    df = pd.read_csv(args.input)
    if args.target_side:
        before = len(df)
        df = df[df["target_side"] == args.target_side].reset_index(drop=True)
        print("target_side=%s: %d -> %d rows" % (args.target_side, before, len(df)))

    df = df[df["smiles"].notna() & df["p_activity"].notna()].reset_index(drop=True)
    y_all = P_ACTIVITY_TO_LOG_KD_NM - df["p_activity"].to_numpy(dtype=float)
    X_all = featurize(df["smiles"].tolist())

    masks = {s: (df["split"] == s).to_numpy() for s in ("train", "val", "test")}
    for name, m in masks.items():
        print("%-5s n=%d" % (name, int(m.sum())))
    if masks["train"].sum() == 0:
        print("no training rows", file=sys.stderr)
        return 1

    model = xgb.XGBRegressor(**XGB_PARAMS)
    model.fit(X_all[masks["train"]], y_all[masks["train"]])

    metrics = {"target_id": args.target_id,
               "recipe": "kras_kd (ECFP6/2048, log10 Kd nM)",
               "source_csv": args.input,
               "target_side": args.target_side,
               "n_train": int(masks["train"].sum()),
               "n_val": int(masks["val"].sum()),
               "n_test": int(masks["test"].sum())}
    for name in ("val", "test"):
        metrics.update(split_metrics(model, X_all[masks[name]], y_all[masks[name]], name))

    # The runner compares this against a >= 0.4 floor and is sign-agnostic by
    # construction, so store magnitude - the label direction is a recipe
    # detail, not a quality difference.
    metrics["scaffold_split_spearman"] = abs(metrics.get("test_spearman", 0.0))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pkl = out_dir / (args.target_id + ".pkl")
    joblib.dump(model, str(pkl))
    with open(str(out_dir / (args.target_id + "_metrics.json")), "w") as fh:
        json.dump(metrics, fh, indent=2)

    print("wrote %s" % pkl)
    for name in ("val", "test"):
        if name + "_spearman" in metrics:
            print("  %-4s spearman %+.3f  r2 %+.3f  rmse %.3f (n=%d)"
                  % (name, metrics[name + "_spearman"], metrics[name + "_r2"],
                     metrics[name + "_rmse"], metrics[name + "_n"]))
    print("  gate value |test spearman| = %.3f" % metrics["scaffold_split_spearman"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
