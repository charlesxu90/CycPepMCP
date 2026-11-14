#!/usr/bin/env python3
"""
Target-agnostic batched design driver for the AfCycDesign workflow.

Why this exists
---------------
Running one design per process makes every design pay for a full XLA
compilation. Measured on an A100 (PCSK9 crop, 107 residues, 14-mer binder):

    one process per design, no cache   241.7 s/design   (baseline)
    one process per design, XLA cache  169   s/design   -30%
    batched + XLA cache                143   s/design   -41%

Both savings are verified bit-identical to the baseline: same sequence, same
pLDDT/iPAE/iPTM/pTM/i_con/loss, and every atom to 0.0 A.

Two independent mechanisms, and you want both:
  * the persistent XLA cache (enabled by default in scripts/gpu_utils.py)
    amortises compilation ACROSS processes and ACROSS targets;
  * batching amortises model construction WITHIN one (target, binder_len),
    which is the unit a single AlphaFold model is built for.

Nothing here is tied to a particular target. Describe any number of targets in
a JSON spec and the driver schedules them over the available GPUs.

Spec format (JSON)
------------------
{
  "output_dir": "designs",
  "chunk": 25,
  "gpus": [0, 1],
  "targets": {
    "<name>": {
      "pdb": "targets/<file>.pdb",
      "chain": "A",
      "hotspots": [12, 15, 19],          # optional; omit for full interface
      "lengths": [14, 16],
      "n_per_length": 500,
      "seed_base": 10000                 # seed = seed_base + len*1000 + index
    }
  }
}

Usage:
    python batch_design_runner.py --spec campaign.json [--container <id>]
                                  [--dry-run]
"""
import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time

AA3TO1 = {
    'ALA': 'A', 'ARG': 'R', 'ASN': 'N', 'ASP': 'D', 'CYS': 'C', 'GLU': 'E',
    'GLN': 'Q', 'GLY': 'G', 'HIS': 'H', 'ILE': 'I', 'LEU': 'L', 'LYS': 'K',
    'MET': 'M', 'PHE': 'F', 'PRO': 'P', 'SER': 'S', 'THR': 'T', 'TRP': 'W',
    'TYR': 'Y', 'VAL': 'V',
}

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def design_id(target, length, index):
    return f"{target}_L{length}_{index:03d}"


def read_sequence(pdb_path, binder_chain="B"):
    """Binder sequence from the FIRST model of a design PDB."""
    seq = []
    with open(pdb_path) as fh:
        for line in fh:
            if line.startswith("ENDMDL"):
                break
            if (line.startswith("ATOM") and line[21] == binder_chain
                    and line[12:16].strip() == "CA"):
                seq.append(AA3TO1.get(line[17:20].strip(), "X"))
    return "".join(seq)


def pending_indices(spec, target, length):
    """Indices with no record yet - makes the whole run resumable."""
    cfg = spec["targets"][target]
    records = spec["records_dir"]
    out = []
    for i in range(cfg["n_per_length"]):
        if not os.path.exists(f"{records}/{design_id(target, length, i)}.json"):
            out.append(i)
    return out


def build_chunks(spec):
    """Work units of (target, length, [indices]). One unit = one process."""
    chunks = []
    for target, cfg in spec["targets"].items():
        for length in cfg["lengths"]:
            todo = pending_indices(spec, target, length)
            size = spec.get("chunk", 25)
            for k in range(0, len(todo), size):
                chunks.append((target, length, todo[k:k + size]))
    # Interleave targets so a stall on one does not starve the others.
    chunks.sort(key=lambda c: (c[2][0] if c[2] else 0, c[0], c[1]))
    return chunks


def run_chunk(spec, target, length, indices, gpu):
    """One batched process; then one record per design, as the funnel expects."""
    cfg = spec["targets"][target]
    base = spec["base"]
    seeds = [cfg["seed_base"] + length * 1000 + i for i in indices]
    names = [design_id(target, length, i) for i in indices]

    cmd = ["docker", "exec", spec["container"], "python",
           "/app/scripts/batch_cyclic_binder_design.py",
           "--pdb", os.path.join(base, cfg["pdb"]),
           "--target_chain", cfg.get("chain", "A"),
           "--binder_len", str(length),
           "--optimizer", spec.get("optimizer", "pssm_semigreedy"),
           "--num_models", str(spec.get("num_models", 2)),
           "--ipae_threshold", str(spec.get("ipae_threshold", 0.15)),
           "--seeds", ",".join(map(str, seeds)),
           "--names", ",".join(names),
           "--prefix", f"{target}_L{length}",
           "--output_dir", os.path.join(base, spec["output_dir"]),
           "--gpu", str(gpu)]
    if cfg.get("hotspots"):
        cmd += ["--hotspot", ",".join(map(str, cfg["hotspots"]))]

    chunk_log = os.path.join(base, spec["output_dir"],
                             f"{target}_L{length}_{indices[0]:03d}_chunk.log")
    t0 = time.time()
    try:
        with open(chunk_log, "w") as lf:
            rc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT,
                                timeout=spec.get("chunk_timeout_s", 36000)).returncode
        err = None
    except Exception as exc:                 # noqa: BLE001 - record, never abort
        rc, err = -1, f"{type(exc).__name__}: {exc}"
    elapsed = time.time() - t0

    # Per-design records are written from whatever actually landed, so a chunk
    # that dies part-way still banks its completed designs.
    written = 0
    for index, seed, name in zip(indices, seeds, names):
        pdb = os.path.join(base, spec["output_dir"], f"{name}.pdb")
        metrics_path = os.path.join(base, spec["output_dir"], f"{name}_metrics.json")
        if not (os.path.exists(pdb) and os.path.exists(metrics_path)):
            continue
        rec = {
            "design_id": name, "target": target, "index": index,
            "binder_len": length, "seed": seed, "gpu": gpu,
            "input_pdb": cfg["pdb"], "container": spec["container"],
            "cmd": " ".join(cmd), "batched": True,
            "chunk_size": len(indices), "chunk_exit_code": rc,
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "exit_code": 0,
        }
        if err:
            rec["chunk_error"] = err
        try:
            rec["design_metrics"] = json.load(open(metrics_path))
        except (OSError, ValueError) as exc:
            rec["error"] = f"unreadable metrics: {exc}"
        rec["sequence"] = read_sequence(pdb) or None
        with open(f"{spec['records_dir']}/{name}.json", "w") as fh:
            json.dump(rec, fh, indent=2)
        written += 1

    log(f"{target} L{length} idx{indices[0]}-{indices[-1]} gpu{gpu} "
        f"{elapsed:.0f}s rc={rc} {written}/{len(indices)} recorded")
    return written


def worker(spec, q, gpu):
    while True:
        try:
            target, length, indices = q.get_nowait()
        except queue.Empty:
            return
        try:
            run_chunk(spec, target, length, indices, gpu)
        finally:
            q.task_done()


def main():
    ap = argparse.ArgumentParser(description="Batched AfCycDesign driver")
    ap.add_argument("--spec", required=True, help="JSON campaign spec")
    ap.add_argument("--container", default=None, help="override spec container")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    spec = json.load(open(args.spec))
    spec.setdefault("base", os.path.dirname(os.path.abspath(args.spec)))
    spec.setdefault("records_dir", os.path.join(spec["base"], "records"))
    if args.container:
        spec["container"] = args.container
    os.makedirs(spec["records_dir"], exist_ok=True)
    os.makedirs(os.path.join(spec["base"], spec["output_dir"]), exist_ok=True)

    chunks = build_chunks(spec)
    total = sum(len(c[2]) for c in chunks)
    log(f"{total} designs in {len(chunks)} chunks "
        f"(chunk={spec.get('chunk', 25)}) over GPUs {spec.get('gpus', [0])}")
    if args.dry_run:
        for target, length, indices in chunks[:10]:
            print(f"  {target} L{length} idx {indices[0]}-{indices[-1]} "
                  f"({len(indices)})")
        if len(chunks) > 10:
            print(f"  ... {len(chunks) - 10} more")
        return 0

    q = queue.Queue()
    for c in chunks:
        q.put(c)
    threads = [threading.Thread(target=worker, args=(spec, q, g), daemon=True)
               for g in spec.get("gpus", [0])]
    t0 = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    log(f"finished {total} designs in {(time.time() - t0) / 3600:.2f} h")
    return 0


if __name__ == "__main__":
    sys.exit(main())
