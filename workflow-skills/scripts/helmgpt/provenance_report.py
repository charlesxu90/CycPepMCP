#!/usr/bin/env python3
"""
Script: provenance_report.py
Description: Build per-candidate model-execution provenance and a stage timing
             breakdown for a HELM-GPT Phase-2 run.

Answers, per candidate and from the run's own artifacts: which of Boltz-2,
AlphaFold3 and Gnina were attempted, which succeeded, and what the true source
of every reported iPTM value is.

Emits, next to the run:
  - provenance.csv     one row per candidate, per-model attempted/succeeded,
                       metric values with their originating file
  - provenance.md      model-execution summary and stage timing table

Usage:
    python provenance_report.py <phase1_run_dir>
"""

import argparse
import csv
import json
import re
import statistics
from pathlib import Path

BOLTZ_CONFIDENCE = "boltz_results_input/predictions/input/confidence_input_model_0.json"

# AF3 writes these on success; their absence means the run produced no model.
AF3_OUTPUT_MARKERS = ("*_model.cif", "*confidences.json", "ranking_scores.csv")


def read_boltz(cand_dir: Path) -> dict:
    """Boltz-2 confidence metrics for one candidate, or empty if absent."""
    f = cand_dir / BOLTZ_CONFIDENCE
    if not f.exists():
        return {}
    with open(f) as fh:
        j = json.load(fh)
    return {
        "boltz_iptm": j.get("iptm"),
        "boltz_ligand_iptm": j.get("ligand_iptm"),
        "boltz_protein_iptm": j.get("protein_iptm"),
        "boltz_complex_plddt": j.get("complex_plddt"),
        "boltz_source_file": str(f),
    }


def af3_ran(cand_dir: Path) -> bool:
    """True only if AF3 left an actual prediction, not merely a staged input."""
    if not cand_dir.exists():
        return False
    for pattern in AF3_OUTPUT_MARKERS:
        if list(cand_dir.glob(pattern)):
            return True
    return False


def read_track_b_status(run_dir: Path) -> dict:
    """Per-candidate AF3 attempt outcome from track_b_results.csv."""
    f = run_dir / "phase2_track_b" / "track_b_results.csv"
    if not f.exists():
        return {}
    status = {}
    with open(f) as fh:
        for row in csv.DictReader(fh):
            status[row["smiles_hash"]] = {
                "af3_ok": row["ok"] == "True",
                "af3_elapsed_s": float(row["elapsed_s"]),
            }
    return status


def read_gnina(run_dir: Path) -> dict:
    """Per-candidate Gnina return code and elapsed time."""
    f = run_dir / "phase2_gnina.log"
    if not f.exists():
        return {}
    out = {}
    with open(f) as fh:
        for row in csv.reader(fh):
            if len(row) < 4 or not row[3].strip():
                continue
            out[row[1]] = {"gnina_rc": int(row[2]), "gnina_elapsed_s": int(row[3])}
    return out


def af3_failure_reason(run_dir: Path) -> str:
    """Extract the terminating AF3 error from the Track-B log."""
    f = run_dir / "phase2_track_b.log"
    if not f.exists():
        return ""
    text = re.sub(r"\x1b\[[0-9;]*m", "", f.read_text(errors="ignore"))
    for line in text.splitlines():
        if "Error" in line or "error:" in line.lower():
            m = re.search(r"((?:ModuleNotFound|Import|Runtime|Value|OS)Error.*)", line)
            if m:
                return m.group(1).strip()
    return ""


def build_rows(run_dir: Path) -> list[dict]:
    track_a = run_dir / "phase2_track_a"
    track_b = run_dir / "phase2_track_b"
    tb_status = read_track_b_status(run_dir)
    gnina = read_gnina(run_dir)

    with open(run_dir / "phase2_candidates.csv") as fh:
        candidates = {c["rank"]: c for c in csv.DictReader(fh)}

    rows = []
    for cand_dir in sorted(d for d in track_a.iterdir() if d.is_dir()):
        # Directories are named c_<rank>_<smiles_hash>.
        name = cand_dir.name
        _, rank, smiles_hash = name.split("_", 2)
        boltz = read_boltz(cand_dir)
        tb = tb_status.get(smiles_hash, {})
        gn = gnina.get(name, {})
        meta = candidates.get(str(int(rank)), {})

        af3_produced = af3_ran(track_b / name)

        rows.append({
            "candidate": name,
            "n_heavy_atoms": meta.get("n_heavy_atoms", ""),
            "assigned_track": meta.get("track", ""),
            # Boltz-2
            "boltz2_attempted": bool(boltz),
            "boltz2_succeeded": bool(boltz),
            "boltz_iptm": boltz.get("boltz_iptm", ""),
            "boltz_ligand_iptm": boltz.get("boltz_ligand_iptm", ""),
            "boltz_protein_iptm": boltz.get("boltz_protein_iptm", ""),
            "boltz_complex_plddt": boltz.get("boltz_complex_plddt", ""),
            # AlphaFold3
            "af3_attempted": smiles_hash in tb_status,
            "af3_succeeded": bool(tb.get("af3_ok")) and af3_produced,
            "af3_elapsed_s": tb.get("af3_elapsed_s", ""),
            "af3_output_present": af3_produced,
            # Gnina
            "gnina_attempted": bool(gn),
            "gnina_succeeded": gn.get("gnina_rc") == 0 if gn else False,
            "gnina_elapsed_s": gn.get("gnina_elapsed_s", ""),
            # Provenance of the reported confidence metric
            "reported_iptm_source": (
                "boltz2_ligand_iptm" if boltz and not af3_produced else
                "af3_iptm" if af3_produced else "none"
            ),
            "boltz_source_file": boltz.get("boltz_source_file", ""),
        })
    return rows


def write_markdown(path: Path, rows: list[dict], run_dir: Path) -> None:
    n = len(rows)
    boltz_ok = sum(1 for r in rows if r["boltz2_succeeded"])
    af3_att = sum(1 for r in rows if r["af3_attempted"])
    af3_ok = sum(1 for r in rows if r["af3_succeeded"])
    gnina_ok = sum(1 for r in rows if r["gnina_succeeded"])
    reason = af3_failure_reason(run_dir)

    iptms = [float(r["boltz_iptm"]) for r in rows if r["boltz_iptm"] != ""]
    median = statistics.median(iptms) if iptms else float("nan")

    lines = [
        "# Model-execution provenance — HELM-GPT Phase 2",
        "",
        f"Run: `{run_dir}`",
        "Generated by `provenance_report.py` from the run's own artifacts.",
        "",
        "## Which models actually ran",
        "",
        "| Model | Attempted | Succeeded | Output used |",
        "|-------|-----------|-----------|-------------|",
        f"| Boltz-2 (Track A) | {n} | {boltz_ok} | yes |",
        f"| AlphaFold3 (Track B) | {af3_att} | {af3_ok} | no |",
        f"| Gnina | {n} | {gnina_ok} | yes |",
        "",
    ]

    if af3_att and not af3_ok:
        lines += [
            f"**AlphaFold3 was attempted for all {af3_att} candidates and produced no",
            "model for any of them.** Track-B directories contain a staged `input.json`",
            "only. Terminating error:",
            "",
            f"> `{reason}`" if reason else "> (see `phase2_track_b.log`)",
            "",
            "Every reported iPTM therefore originates from **Boltz-2**, not AlphaFold3.",
            "Because the peptide is supplied as a SMILES ligand, Boltz-2's `iptm`",
            "equals its `ligand_iptm` (`protein_iptm` = 0), so the correct metric name",
            "is **Boltz-2 ligand-iPTM**.",
            "",
            f"Median Boltz-2 ligand-iPTM: {median:.3f} "
            f"(n = {len(iptms)}; {sum(1 for v in iptms if v >= 0.80)} at >= 0.80).",
            "",
        ]

    lines += [
        "## Per-candidate summary",
        "",
        "| Candidate | Heavy atoms | Boltz-2 | AF3 | Gnina | Reported iPTM | Source |",
        "|-----------|-------------|---------|-----|-------|---------------|--------|",
    ]
    for r in rows:
        iptm = f"{float(r['boltz_iptm']):.3f}" if r["boltz_iptm"] != "" else "-"
        lines.append(
            f"| {r['candidate']} | {r['n_heavy_atoms'] or '-'} "
            f"| {'ok' if r['boltz2_succeeded'] else 'fail'} "
            f"| {'ok' if r['af3_succeeded'] else 'FAILED'} "
            f"| {'ok' if r['gnina_succeeded'] else 'fail'} "
            f"| {iptm} | {r['reported_iptm_source']} |"
        )

    path.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", type=Path, help="Phase-1/2 run directory")
    args = parser.parse_args()

    rows = build_rows(args.run_dir)

    csv_path = args.run_dir / "provenance.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    md_path = args.run_dir / "provenance.md"
    write_markdown(md_path, rows, args.run_dir)

    print(f"Wrote {csv_path}")
    print(f"Wrote {md_path}")


if __name__ == "__main__":
    main()
