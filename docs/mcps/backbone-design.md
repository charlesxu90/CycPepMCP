---
title: Backbone Design
layout: default
parent: MCP Catalog
nav_order: 1
---

# Backbone Design MCPs

Generate cyclic peptide backbones, either unconditionally or against a target surface.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `rfpeptides_mcp` | docker | RFdiffusion All-Atom for cyclic peptide backbone generation |
| `boltzgen_mcp` | docker | BoltzGen binder design |
| `cyc_builder_mcp` | python | Structure-based cyclic peptide design with MCTS and fragment assembly |
| `pepflowww_mcp` | python | Full-atom peptide design via multi-modal flow matching (ICML 2024) |
| `cyclicchamp_mcp` | uv | Heuristic energy-based cyclic peptide design (CyclicChamp) |
| `highplay_mcp` | uv | RL-based cyclic peptide sequence design using MCTS |

## Install

```bash
# Docker MCPs — local build is faster than pulling from GHCR
cd tool-mcps/rfpeptides_mcp && docker build -t rfpeptides_mcp:latest . && cd ../..
cpmcp install rfpeptides_mcp

# Lightweight MCPs
cpmcp install cyclicchamp_mcp
cpmcp install highplay_mcp
```

## rfpeptides_mcp

The backbone generator behind the [RFpeptides workflow]({{ site.baseurl }}/workflows/rfpeptides). Three entry points, all asynchronous:

| Tool | Purpose |
|------|---------|
| `submit_cyclic_backbone` | Unconditional cyclic backbone generation |
| `submit_cyclic_binder` | Cyclic binder against a target structure |
| `submit_cyclic_binder_with_hotspots` | Binder targeted at specified epitope residues |
| `validate_pdb_file` | Check a target PDB before submitting |

Output convention: the designed peptide is **chain A**, the target is **chain B**. This is the opposite of AfCycDesign — see [Chain conventions]({{ site.baseurl }}/architecture#chain-conventions).

{: .note }
> Backbone generation is the slowest stage of the protocol. Budget roughly 10–90 minutes per batch depending on target size and the number of designs.
