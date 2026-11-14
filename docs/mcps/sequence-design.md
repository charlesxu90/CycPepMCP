---
title: Sequence Design
layout: default
parent: MCP Catalog
nav_order: 2
---

# Sequence Design MCPs

Choose a sequence for a given backbone, or generate macrocycles from scratch.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `proteinmpnn_mcp` | docker | ProteinMPNN inverse folding |
| `ligandmpnn_mcp` | docker | LigandMPNN structure-aware sequence design |
| `helm_gpt_mcp` | docker | GPT-based de novo macrocyclic peptide design with HELM support |

## Install

```bash
cd tool-mcps/proteinmpnn_mcp && docker build -t proteinmpnn_mcp:latest . && cd ../..
cpmcp install proteinmpnn_mcp
```

## proteinmpnn_mcp

Used in stage 2 of the [RFpeptides workflow]({{ site.baseurl }}/workflows/rfpeptides), in CA-only mode because RFdiffusion backbones carry no side chains:

| Parameter | Value | Why |
|-----------|-------|-----|
| `model` | `v_48_020` | CA-only model |
| `temperature` | `0.0001` | Near-deterministic, take the argmax sequence |
| `omit_AAs` | `"C"` | Keep free cysteines out of a head-to-tail cyclic peptide |
| `chains` | `"A"` | Design the peptide only; the target is fixed |

## helm_gpt_mcp

Generates macrocycles in [HELM](https://www.openhelm.org/) notation, so non-canonical residues, N-methylation, D-amino acids and side-chain cyclisation are all representable — none of which fit the 20-letter alphabet the inverse-folding models use.

It drives the [HELM-GPT workflow]({{ site.baseurl }}/workflows/helmgpt) through reinforcement learning against a reward that sums a target-affinity model and a permeability model.

{: .note }
> The affinity reward models are XGBoost regressors trained on a 2048-bit radius-3 Morgan fingerprint against `log10(Kd / nM)`, so **lower is more potent**. They are loaded inside the agent's Python 3.7 environment; a model pickled by a newer XGBoost cannot be read there.
