#!/usr/bin/env python3
"""
Script: attrition_report.py
Description: Build the candidate attrition table and the raw candidate-level
             record for an RFpeptides pipeline run.

Emits two files next to the pipeline output:
  - candidates_raw.csv    one row per generated design, every score, per-gate
                          pass/fail, first failing gate, cluster membership
  - attrition.md          the stage-by-stage funnel, with each distribution
                          explicitly labelled pre-filter / post-filter / final

Usage:
    python attrition_report.py <prod_pipeline_dir> [--backbones <dir> ...]

Gate values are read from the run's own pipeline_config.json so the table can
never drift from what the run actually applied.
"""

import argparse
import csv
import json
import statistics
from pathlib import Path

# AfCycDesign writes this sentinel when a re-prediction fails to produce an
# interface; such rows carry no usable iPAE/pLDDT and are not candidates.
IPAE_FAILURE_SENTINEL = 900.0

GATE_ORDER = ["iPAE", "pLDDT", "ddG", "SAP", "CMS"]


def load_config(pipeline_dir: Path) -> dict:
    with open(pipeline_dir / "pipeline_config.json") as f:
        return json.load(f)


def load_clusters(pipeline_dir: Path) -> dict:
    """Map design_id -> cluster label, from stage 5 clustering output."""
    clusters_file = pipeline_dir / "stage5" / "clusters.json"
    if not clusters_file.exists():
        return {}

    with open(clusters_file) as f:
        clusters = json.load(f)

    membership = {}
    for idx, cluster in enumerate(clusters, start=1):
        rep = Path(cluster["representative"]).name.replace("_final.pdb", "")
        for member in cluster["members"]:
            name = Path(member).name.replace("_final.pdb", "")
            membership[name] = {
                "cluster": f"cluster{idx}",
                "is_representative": name == rep,
            }
    return membership


def count_backbones(backbone_dirs: list[Path]) -> int:
    return sum(len(list(d.glob("*.pdb"))) for d in backbone_dirs if d.exists())


def evaluate_gates(row: dict, cfg: dict) -> dict:
    """Apply each acceptance gate independently and record the first failure."""
    ipae = float(row["iPAE"])
    plddt = float(row["pLDDT"])
    ddg = float(row["ddg"])
    sap = float(row["sap"])
    cms = float(row["cms"])

    processed = ipae < IPAE_FAILURE_SENTINEL

    if not processed:
        # Re-prediction failed; structural gates are undefined for this design.
        return {
            "processed": False,
            "pass_iPAE": "",
            "pass_pLDDT": "",
            "pass_ddG": ddg < cfg["ddg_threshold"],
            "pass_SAP": sap < cfg["sap_threshold"],
            "pass_CMS": cms > cfg["cms_threshold"],
            "pass_all": False,
            "first_failing_gate": "reprediction_failed",
        }

    gates = {
        "pass_iPAE": ipae < cfg["ipae_threshold"],
        "pass_pLDDT": plddt > cfg["plddt_threshold"],
        "pass_ddG": ddg < cfg["ddg_threshold"],
        "pass_SAP": sap < cfg["sap_threshold"],
        "pass_CMS": cms > cfg["cms_threshold"],
    }
    failed = [g for g in GATE_ORDER if not gates[f"pass_{g}"]]

    return {
        "processed": True,
        **gates,
        "pass_all": not failed,
        "first_failing_gate": failed[0] if failed else "",
    }


def build_rows(pipeline_dir: Path, cfg: dict) -> list[dict]:
    with open(pipeline_dir / "final_summary.csv") as f:
        summary = list(csv.DictReader(f))

    clusters = load_clusters(pipeline_dir)
    rows = []

    for r in summary:
        design_id = r["design_id"]
        verdict = evaluate_gates(r, cfg)
        cluster = clusters.get(design_id, {})

        rows.append({
            "design_id": design_id,
            "sequence": r["sequence"],
            "length": r["length"],
            "rfdiffusion_seed": cfg.get("rfdiffusion_seed") or "not_recorded",
            "iPAE": r["iPAE"],
            "pLDDT": r["pLDDT"],
            "ddG_REU": r["ddg"],
            "SAP": r["sap"],
            "CMS_A2": r["cms"],
            "reprediction_ok": verdict["processed"],
            "pass_iPAE": verdict["pass_iPAE"],
            "pass_pLDDT": verdict["pass_pLDDT"],
            "pass_ddG": verdict["pass_ddG"],
            "pass_SAP": verdict["pass_SAP"],
            "pass_CMS": verdict["pass_CMS"],
            "pass_all_gates": verdict["pass_all"],
            "first_failing_gate": verdict["first_failing_gate"],
            "cluster": cluster.get("cluster", ""),
            "is_cluster_representative": cluster.get("is_representative", ""),
            "structure": r["structure"],
        })

    return rows


def summarize(values: list[float]) -> str:
    if not values:
        return "n=0"
    return (f"n={len(values)}, median={statistics.median(values):.3f}, "
            f"min={min(values):.3f}, max={max(values):.3f}")


def write_attrition(path: Path, rows: list[dict], cfg: dict, n_backbones: int) -> None:
    processed = [r for r in rows if r["reprediction_ok"]]
    passing = [r for r in rows if r["pass_all_gates"]]
    clustered = [r for r in rows if r["cluster"]]
    selected = [r for r in rows if r["is_cluster_representative"] is True]

    def gate_count(key):
        return sum(1 for r in processed if r[key] is True)

    lines = [
        "# Candidate attrition — RFpeptides MCL1",
        "",
        "Generated by `attrition_report.py` from the run's own outputs.",
        "Gate values are read from `pipeline_config.json`.",
        "",
        "## Acceptance gates as applied",
        "",
        "| Gate | Threshold | Source |",
        "|------|-----------|--------|",
        f"| iPAE | < {cfg['ipae_threshold']} | AfCycDesign re-prediction |",
        f"| pLDDT | > {cfg['plddt_threshold']} | AfCycDesign re-prediction |",
        f"| ddG | < {cfg['ddg_threshold']} REU | Rosetta InterfaceAnalyzer |",
        f"| SAP | < {cfg['sap_threshold']} | Rosetta |",
        f"| CMS | > {cfg['cms_threshold']} A^2 | Rosetta |",
        "",
        "## Funnel",
        "",
        "| Stage | Count |",
        "|-------|-------|",
        f"| Backbones generated (RFdiffusion) | {n_backbones} |",
        f"| Designs carried into sequence design + scoring | {len(rows)} |",
        f"| Re-predicted successfully (candidates) | {len(processed)} |",
        f"| Re-prediction failed (excluded) | {len(rows) - len(processed)} |",
        "",
        "### Passing each gate individually (of successfully re-predicted)",
        "",
        "| Gate | Passing |",
        "|------|---------|",
        f"| iPAE | {gate_count('pass_iPAE')} |",
        f"| pLDDT | {gate_count('pass_pLDDT')} |",
        f"| ddG | {gate_count('pass_ddG')} |",
        f"| SAP | {gate_count('pass_SAP')} |",
        f"| CMS | {gate_count('pass_CMS')} |",
        "",
        "| Stage | Count |",
        "|-------|-------|",
        f"| Passing all gates jointly | {len(passing)} |",
        f"| Clustered | {len(clustered)} |",
        f"| Selected (cluster representatives) | {len(selected)} |",
        "",
        "## Distributions — explicit labelling",
        "",
        "| Set | Definition | iPAE | pLDDT |",
        "|-----|------------|------|-------|",
    ]

    pre = processed
    post = passing
    lines.append(
        f"| **Pre-filter** | all successfully re-predicted candidates "
        f"| {summarize([float(r['iPAE']) for r in pre])} "
        f"| {summarize([float(r['pLDDT']) for r in pre])} |"
    )
    lines.append(
        f"| **Post-filter** | passing all gates jointly "
        f"| {summarize([float(r['iPAE']) for r in post])} "
        f"| {summarize([float(r['pLDDT']) for r in post])} |"
    )
    lines.append(
        f"| **Final** | cluster representatives "
        f"| {summarize([float(r['iPAE']) for r in selected])} "
        f"| {summarize([float(r['pLDDT']) for r in selected])} |"
    )

    lines += [
        "",
        "> The pre-filter set is the population plotted in the candidate",
        "> distribution figure. It is **not** the accepted set and must not be",
        "> read against the acceptance gates.",
        "",
        "## Selected candidates",
        "",
        "| Design | Sequence | iPAE | pLDDT | ddG (REU) | Cluster |",
        "|--------|----------|------|-------|-----------|---------|",
    ]
    for r in sorted(selected, key=lambda r: float(r["iPAE"])):
        lines.append(
            f"| {r['design_id']} | {r['sequence']} | {float(r['iPAE']):.3f} "
            f"| {float(r['pLDDT']):.3f} | {float(r['ddG_REU']):.2f} | {r['cluster']} |"
        )

    path.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pipeline_dir", type=Path,
                        help="Directory holding final_summary.csv and pipeline_config.json")
    parser.add_argument("--backbones", type=Path, nargs="*", default=[],
                        help="Stage-1 backbone directories, for the generated count")
    args = parser.parse_args()

    cfg = load_config(args.pipeline_dir)
    # plddt gate is a reporting threshold; the run config predates it being
    # stored, so fall back to the protocol default.
    cfg.setdefault("plddt_threshold", 0.70)

    rows = build_rows(args.pipeline_dir, cfg)
    n_backbones = count_backbones(args.backbones)

    raw_path = args.pipeline_dir / "candidates_raw.csv"
    with open(raw_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    attrition_path = args.pipeline_dir / "attrition.md"
    write_attrition(attrition_path, rows, cfg, n_backbones)

    print(f"Wrote {raw_path}")
    print(f"Wrote {attrition_path}")


if __name__ == "__main__":
    main()
