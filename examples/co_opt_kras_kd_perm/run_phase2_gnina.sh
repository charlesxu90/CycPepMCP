#!/bin/bash
# Phase 2 Gnina: re-dock each candidate's ligand against the predicted
# receptor (extracted from the Boltz-2 complex), with autobox seeded from
# the Boltz-2 ligand pose. Produces CNN + Vina scores per candidate.
#
# Usage:
#   bash run_phase2_gnina.sh <run_dir> [device] [stride] [offset]
#
# Docking a ~90-heavy-atom macrocycle costs minutes, so a target's 20
# candidates are split across both GPUs: stride=2 offset=0 takes the
# even-ranked candidates, offset=1 the odd ones. Each lane writes its own
# CSV (gnina_results_s<stride>o<offset>.csv) so the two never race on one
# file; merge_gnina_lanes concatenates them into gnina_results.csv, which is
# what Phase 3 reads. stride=1 (the default) keeps the original single-lane
# behaviour and writes gnina_results.csv directly.
#
# Requires Track A complete (Boltz-2 PDBs).
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
GNINA_ENV="$REPO_ROOT/tool-mcps/gnina_mcp/env"
GNINA="$GNINA_ENV/bin/gnina"
export LD_LIBRARY_PATH="$GNINA_ENV/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

if [ -z "${1:-}" ]; then echo "Usage: $0 <run_dir> [device] [stride] [offset]" >&2; exit 1; fi
RUN_DIR="$1"
DEVICE="${2:-0}"
STRIDE="${3:-1}"
OFFSET="${4:-0}"
TRACK_A="$RUN_DIR/phase2_track_a"
[ -d "$TRACK_A" ] || { echo "Missing $TRACK_A" >&2; exit 1; }

OUT="$RUN_DIR/phase2_gnina"
mkdir -p "$OUT"

if [ "$STRIDE" -eq 1 ]; then
  CSV="$OUT/gnina_results.csv"
else
  CSV="$OUT/gnina_results_s${STRIDE}o${OFFSET}.csv"
fi
echo "rank,smiles_hash,rc,elapsed_s,vina_affinity,intramol,cnn_pose,cnn_affinity" > "$CSV"

for cdir in "$TRACK_A"/c_*/; do
  pdb=$(find "$cdir/boltz_results_input/predictions/input" -name "input_model_0.pdb" | head -1)
  if [ -z "$pdb" ] || [ ! -f "$pdb" ]; then echo "skip $cdir (no PDB)"; continue; fi
  base=$(basename "$cdir")
  rank=$(echo "$base" | sed -E 's/c_0?([0-9]+)_.*/\1/')
  hash=$(echo "$base" | sed -E 's/c_[0-9]+_(.*)\//\1/; s|/$||')
  hash=${hash%/}
  if [ $(( 10#$rank % STRIDE )) -ne "$OFFSET" ]; then continue; fi

  cd_out="$OUT/$base"
  mkdir -p "$cd_out"

  # Split protein (chain A) and ligand (chain B / HETATM LIG) from Boltz PDB.
  # Use python+rdkit/biopython-free approach with awk to keep deps minimal.
  rec="$cd_out/receptor.pdb"
  lig="$cd_out/ligand.pdb"
  awk '/^ATOM/ && substr($0,22,1)=="A"' "$pdb" > "$rec"
  awk '/^HETATM/ && substr($0,22,1)=="B"' "$pdb" > "$lig"

  log="$cd_out/gnina.log"
  out_sdf="$cd_out/docked.sdf"

  start=$(date +%s)
  # gnina loads its CNN weights onto cuda:0 whatever --device says, so
  # "--device 1" mixes cuda:0 weights with cuda:1 tensors and aborts with a
  # core dump. Select the card through the environment and always let gnina
  # call it device 0. The &&/|| pair keeps one bad candidate from taking the
  # whole lane down under set -e, while still recording the real rc.
  CUDA_VISIBLE_DEVICES="$DEVICE" "$GNINA" \
    -r "$rec" \
    -l "$lig" \
    --autobox_ligand "$lig" \
    --num_modes 9 \
    --exhaustiveness 8 \
    --cnn_scoring rescore \
    --device 0 \
    --out "$out_sdf" \
    > "$log" 2>&1 && rc=0 || rc=$?
  elapsed=$(( $(date +%s) - start ))

  # gnina's pose table is "mode | affinity | intramol | CNN pose score | CNN
  # affinity". Match the mode-1 row by its fields rather than by a fixed
  # indent: v1.3.2 pads the mode column to 5 characters, so an anchored
  # "^   1" pattern silently matches nothing and writes blank scores.
  read -r vina intramol cnn_pose cnn_aff <<<"$(
      awk '$1=="1" && NF==5 {print $2, $3, $4, $5; exit}' "$log")"
  echo "$rank,$hash,$rc,$elapsed,$vina,$intramol,$cnn_pose,$cnn_aff" | tee -a "$CSV"
done

echo
echo "wrote: $CSV"
