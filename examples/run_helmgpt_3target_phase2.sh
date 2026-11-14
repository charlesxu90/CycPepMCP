#!/usr/bin/env bash
# Phase 2 structural evaluation for the three HELM-GPT cases, on two GPUs.
#
# Stage 1 runs the two structural predictors as independent lanes:
#   GPU 0 : Track A, Boltz-2 affinity + complex        (~2.5 min/candidate)
#   GPU 1 : Track B, AlphaFold3 complex                (~2 min/candidate)
# Stage 2 runs Gnina, which cannot start earlier because it re-docks into the
# receptor extracted from the Boltz-2 complex. Docking a ~90-heavy-atom
# macrocycle costs minutes, so Gnina is the long pole: run as one lane it
# would leave GPU 1 idle for hours after Track B finishes. Instead each
# target's 20 candidates are split even/odd across both cards and the two
# per-lane CSVs are merged into the gnina_results.csv Phase 3 reads.
#
# Each target carries its own MSA; passing the wrong .a3m silently predicts
# the wrong complex, so the a3m path is derived from the target name rather
# than defaulted.
#
# Usage: bash examples/run_helmgpt_3target_phase2.sh [phase1_stamp]
#        TARGETS="mdm2p53_perm:mdm2p53" bash ... <stamp>   # resume a subset
#        STAGE=2 bash ... <stamp>                          # Gnina only
set -uo pipefail

ROOT=/home/xux/Desktop/AgentMCP/CycPepMCP
EX=$ROOT/examples/co_opt_kras_kd_perm
OUT=$ROOT/results/helmgpt_3target
STAMP=${1:-20261102_192136}
STAGE=${STAGE:-0}   # 0 = both stages, 1 = predictors only, 2 = Gnina only

# task:target_dir — target_dir names the a3m under results/helmgpt_3target/targets
TARGETS=${TARGETS:-"kras_perm:kras mdm2p53_perm:mdm2p53 pd1pdl1_perm:pd1pdl1"}

run_dir_of() { echo "$OUT/${1}/phase1_$STAMP"; }
a3m_of()     { echo "$OUT/targets/${1}/target.a3m"; }

lane_track_a() {
    for entry in $TARGETS; do
        task=${entry%%:*}; tgt=${entry##*:}
        run_dir=$(run_dir_of "$task")
        echo "[$(date +%H:%M:%S)] track_a: $task"
        CUDA_VISIBLE_DEVICES=0 bash "$EX/run_phase2_track_a.sh" \
            "$run_dir" "$(a3m_of "$tgt")" > "$run_dir/track_a.log" 2>&1
        echo "[$(date +%H:%M:%S)] track_a: $task rc=$?"
    done
}

lane_track_b() {
    for entry in $TARGETS; do
        task=${entry%%:*}; tgt=${entry##*:}
        run_dir=$(run_dir_of "$task")
        echo "[$(date +%H:%M:%S)] track_b: $task"
        bash "$EX/run_phase2_track_b.sh" \
            "$run_dir" 1 "$(a3m_of "$tgt")" > "$run_dir/track_b.log" 2>&1
        echo "[$(date +%H:%M:%S)] track_b: $task rc=$?"
    done
}

gnina_target() {   # both GPUs on one target's candidate list
    local run_dir=$1
    bash "$EX/run_phase2_gnina.sh" "$run_dir" 0 2 0 > "$run_dir/gnina_gpu0.log" 2>&1 &
    local p0=$!
    bash "$EX/run_phase2_gnina.sh" "$run_dir" 1 2 1 > "$run_dir/gnina_gpu1.log" 2>&1 &
    local p1=$!
    wait $p0 $p1
    merge_gnina_lanes "$run_dir/phase2_gnina"
}

merge_gnina_lanes() {
    local d=$1
    { head -n 1 "$d"/gnina_results_s2o0.csv
      tail -q -n +2 "$d"/gnina_results_s2o*.csv | sort -t, -k1,1n
    } > "$d/gnina_results.csv"
    echo "  merged $(($(wc -l < "$d/gnina_results.csv") - 1)) rows -> $d/gnina_results.csv"
}

if [ "$STAGE" -ne 2 ]; then
    echo "[$(date +%H:%M:%S)] stage 1: Track A (gpu0) || Track B (gpu1)"
    lane_track_a & pid_a=$!
    lane_track_b & pid_b=$!
    wait $pid_a; rc_a=$?
    wait $pid_b; rc_b=$?
    echo "[$(date +%H:%M:%S)] stage 1 done trackA=$rc_a trackB=$rc_b"
fi

if [ "$STAGE" -ne 1 ]; then
    for entry in $TARGETS; do
        task=${entry%%:*}
        echo "[$(date +%H:%M:%S)] gnina: $task (both GPUs)"
        gnina_target "$(run_dir_of "$task")"
    done
fi
echo "[$(date +%H:%M:%S)] phase 2 finished"
