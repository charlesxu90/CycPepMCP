---
title: Docking & Physics
layout: default
parent: MCP Catalog
nav_order: 4
---

# Docking & Physics MCPs

Pose generation, interface scoring and Rosetta protocols.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `gnina_mcp` | docker | CNN-enhanced molecular docking, scoring and virtual screening |
| `rosetta_mcp` | docker | Protein modelling and design with the Rosetta suite |
| `rosetta_kic_mcp` | docker | Rosetta KIC and GeneralizedKIC protocols for cyclic peptides |
| `haddock3_mcp` | uv | HADDOCK3 integrative modelling for biomolecular docking |
| `adcp_mcp` | python | AutoDock CrankPep conformational sampling |

## Install

```bash
cd tool-mcps/gnina_mcp && docker build -t gnina_mcp:latest . && cd ../..
cpmcp install gnina_mcp

cpmcp install haddock3_mcp     # uv, no GPU
```

## rosetta_kic_mcp

Supplies the cyclic-peptide protocols the [RFpeptides workflow]({{ site.baseurl }}/workflows/rfpeptides) depends on:

- **FastRelax with `PeptideCyclizeMover`** — relax a design while keeping the head-to-tail bond closed, four rounds interleaved with ProteinMPNN
- **Interface metrics** — `ddG`, SAP (aggregation propensity) and CMS (contact molecular surface) for stage 4 filtering

{: .warning }
> `ddG` is the Rosetta `Ddg` filter output, in **Rosetta Energy Units**. REU is not a calibrated free energy: do not report it as kcal/mol or compare it with an experimental ΔG without a target-specific calibration.

Interface metrics require PyRosetta inside the container. If the import fails the metric script must exit non-zero — a silent fallback that emits placeholder numbers is indistinguishable from a successful run in the output CSV.

## gnina_mcp

Docks a ligand into a receptor and rescores the poses with a CNN, returning both the Vina affinity and a CNN pKd. Used as the physics check in the [HELM-GPT workflow]({{ site.baseurl }}/workflows/helmgpt).

{: .note }
> Gnina loads its CNN weights onto `cuda:0` regardless of `--device`. To use a second GPU, select the card with `CUDA_VISIBLE_DEVICES` and let gnina call it device 0; passing `--device 1` mixes devices and aborts.
