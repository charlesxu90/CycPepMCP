#!/usr/bin/env bash
# Phase 1 RL co-optimization for the three HELM-GPT cases.
#
# All three share the permeability prior and the permeability scorer; they
# differ only in which Kd predictor the reward sums in. Keeping the prior,
# n_steps, batch_size and loss_type identical across the three is what makes
# the per-target reward curves comparable - change one for one target and the
# comparison is gone.
#
# CPL loss
# --------
# LOSS_TYPE selects the agent objective and defaults to `reinvent`, i.e. the
# contrastive-preference term is OFF. `train_agent.py` also accepts `cpl`
# (CPL alone) and `reinvent_cpl` (REINVENT + alpha*CPL, the upstream default);
# pass one of those as the 3rd argument to turn it back on.
#
# Memory
# ------
# One task per GPU, in waves. The agent is only 6.4M parameters, but
# autoregressive sampling over a 140-token context keeps the whole forward
# alive, so peak memory grows superlinearly in batch: batch 32 sits near
# 17 GB steady and batch 64 cannot complete a single step on a 40 GB card.
# BATCH below is the measured ceiling with headroom for the spike a batch of
# unusually long sequences causes - raising it trades the whole run for a
# step-200 OOM. PYTORCH_CUDA_ALLOC_CONF=expandable_segments is NOT available
# here (torch 1.12; it landed in 2.1), so max_split_size_mb is the only
# fragmentation lever.
#
# Usage: bash examples/run_helmgpt_3target.sh [n_steps] [batch_size] [loss_type]
set -uo pipefail

ROOT=/home/xux/Desktop/AgentMCP/CycPepMCP
REPO=$ROOT/tool-mcps/helm_gpt_mcp/repo/helm-gpt
PY=$ROOT/tool-mcps/helm_gpt_mcp/env_py3.7/bin/python
PRIOR=$ROOT/examples/co_opt_kras_kd_perm/perm_prior/gpt_model_final_0.105.pt

N_STEPS=${1:-500}
BATCH=${2:-24}
LOSS_TYPE=${3:-reinvent}
STAMP=$(date +%Y%m%d_%H%M%S)
OUT=$ROOT/results/helmgpt_3target

# Waves of one task per GPU. kras_perm is the positive control.
WAVES="kras_perm:0,mdm2p53_perm:1 pd1pdl1_perm:0"

mkdir -p "$OUT"
echo "[$(date +%H:%M:%S)] n_steps=$N_STEPS batch=$BATCH loss=$LOSS_TYPE stamp=$STAMP"

cd "$REPO" || exit 1
rc=0
for wave in $WAVES; do
pids=""
for entry in $(echo "$wave" | tr ',' ' '); do
    task=${entry%%:*}
    gpu=${entry##*:}
    run_dir=$OUT/$task/phase1_$STAMP
    mkdir -p "$run_dir"
    CUDA_VISIBLE_DEVICES=$gpu PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512 \
        nohup "$PY" train_agent.py \
        --prior "$PRIOR" \
        --output_dir "$run_dir" \
        --task "$task" \
        --n_steps "$N_STEPS" \
        --batch_size "$BATCH" \
        --loss_type "$LOSS_TYPE" \
        --save_per_n_steps 100 \
        > "$run_dir/train.log" 2>&1 &
    pids="$pids $!"
    echo "  $task -> gpu$gpu pid=$! $run_dir"
done

echo "[$(date +%H:%M:%S)] waiting on$pids"
for p in $pids; do
    wait "$p" || rc=1
done
done
echo "[$(date +%H:%M:%S)] all finished rc=$rc"
exit $rc
