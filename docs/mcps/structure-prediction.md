---
title: Structure Prediction
layout: default
parent: MCP Catalog
nav_order: 3
---

# Structure Prediction MCPs

Predict cyclic peptide structures and peptide–target complexes.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `afcycdesign_mcp` | docker | AlphaFold-based cyclic peptide design and validation |
| `alphafold3_mcp` | docker | AlphaFold3 biomolecular structure prediction |
| `highfold3_mcp` | docker | AlphaFold3 with CycPOEM and a cyclisation switch |
| `highfold_med_mcp` | docker | AlphaFold fine-tuned for cyclic peptides |
| `boltz_mcp` | docker | Boltz-2 structure and binding-affinity prediction |

## Install

```bash
cd tool-mcps/afcycdesign_mcp && docker build -t afcycdesign_mcp:latest . && cd ../..
cpmcp install afcycdesign_mcp
```

These MCPs need model weights in the cache. `cpmcp install` creates the directories; see [Installation]({{ site.baseurl }}/installation#step-5--configure-the-cache).

| MCP | Cache subpath |
|-----|---------------|
| `afcycdesign_mcp` | `model/alphafold2/` |
| `alphafold3_mcp` | `model/alphafold3/` |
| `boltz_mcp` | `model/boltz/` |

## afcycdesign_mcp

Serves two roles: it is the optimiser behind the [AfCycDesign workflow]({{ site.baseurl }}/workflows/afcycdesign), and the validator in stage 3 of the [RFpeptides workflow]({{ site.baseurl }}/workflows/rfpeptides).

| Tool | Purpose |
|------|---------|
| `submit_binder_design` | AF2-guided cyclic binder optimisation |
| `submit_complex_prediction` | Re-predict a peptide–target complex |
| `submit_structure_prediction` | Predict a cyclic peptide alone |
| `submit_fixbb_design` | Fixed-backbone design |
| `submit_hallucination` | Unconstrained hallucination |

Chain convention: target is **chain A**, binder is **chain B** — the opposite of RFpeptides output.

{: .warning }
> Design-time metrics are the optimiser's own objective and are optimistic by construction. Judge designs on a separate re-prediction of the complex, not on the values the design run reports.

## boltz_mcp

Predicts a complex from a protein sequence plus a ligand SMILES, and returns a binding-affinity estimate from a three-head ensemble. It accepts ligands up to **128 heavy atoms**; larger macrocycles must go to AlphaFold3 instead, which is what the HELM-GPT workflow's routing threshold encodes.

Passing an MSA with `msa_path` skips the MMseqs2 search and is far faster for repeated runs against one target.

{: .note }
> ColabFold writes a trailing NUL byte into its `.a3m` files, on which the Boltz parser raises `KeyError: '\x00'` — but only when the MSA has fewer than 8192 sequences, since truncation otherwise removes it. Strip it with `tr -d "\000"` when staging an alignment.
