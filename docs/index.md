---
title: Home
layout: default
nav_order: 1
---

# CycPepMCP

**Democratizing Cyclic Peptide Design with Agentic AI**
{: .fs-6 .fw-300 }

[Get Started]({{ site.baseurl }}/installation){: .btn .btn-primary .fs-5 .mb-4 .mb-md-0 .mr-2 }
[View on GitHub](https://github.com/charlesxu90/CycPepMCP){: .btn .fs-5 .mb-4 .mb-md-0 }

---

<img src="{{ site.baseurl }}/assets/images/cycpepmcp-overview.png" alt="CycPepMCP overview" loading="eager">

## What is CycPepMCP?

CycPepMCP is a cyclic peptide engineering toolkit built on the **Model Context Protocol (MCP)**. It gives Claude Code a registry of **38 MCP servers** — 28 in-house tool-MCPs and 10 public ones — a **workflow skill system** that chains them into complete design protocols, and two **CLI tools** (`cpmcp`, `cpskill`) to manage everything.

Cyclic peptides sit between small molecules and biologics: large enough to cover flat protein–protein interfaces, small enough to be synthesised chemically. Designing them means moving between backbone generation, sequence design, structure prediction, docking, MD and permeability modelling — each a separate codebase with its own environment. CycPepMCP wraps each one as an MCP server so an agent can run the whole protocol end to end.

This is part of the [MacromNex](https://github.com/MacromNex) ecosystem.

## Key Features

- **38 MCP servers** — backbone generation, sequence design, structure prediction, docking, molecular dynamics, membrane permeability, plus public database and literature MCPs
- **Three workflow skills** — complete binder-design protocols that orchestrate several MCPs through Claude Code
- **Three runtimes** — `uv` (lightweight CPU), `docker` (GPU, complex dependencies) and `python` (conda), chosen per tool
- **Centralised cache** — one `$MACROMNEX_CACHE` root for databases and model weights, auto-mounted into containers
- **Auto MCP creation** — turn any GitHub repository into an MCP server with `cpmcp create`

## Demo Workflows

### RFpeptides Binder Design

The full five-stage protocol: RFdiffusion generates cyclic backbones against the target, four rounds of ProteinMPNN and Rosetta FastRelax design the sequence, AfCycDesign re-predicts each design, Rosetta scores the interface, and survivors are clustered and ranked.

**Required MCPs:** rfpeptides_mcp, proteinmpnn_mcp, rosetta_kic_mcp, afcycdesign_mcp

[Learn more]({{ site.baseurl }}/workflows/rfpeptides){: .btn .btn-outline }

### AfCycDesign Binder Design

A lighter seven-stage route that optimises a cyclic binder directly through AlphaFold, then re-predicts every design as a complex to get unbiased pLDDT and iPAE before ranking.

**Required MCPs:** afcycdesign_mcp

[Learn more]({{ site.baseurl }}/workflows/afcycdesign){: .btn .btn-outline }

### HELM-GPT Co-optimisation

Reinforcement learning over macrocycles with non-canonical amino acids, co-optimising target affinity and membrane permeability, then evaluating structures with Boltz-2 or AlphaFold3 and docking with Gnina.

**Required MCPs:** helm_gpt_mcp, boltz_mcp, alphafold3_mcp, gnina_mcp

[Learn more]({{ site.baseurl }}/workflows/helmgpt){: .btn .btn-outline }

## Quick Example

```bash
# Install CycPepMCP
mamba env create -f environment.yml -y
mamba activate cycpepmcp
pip install -r requirements.txt
pip install -e .

# Install a workflow skill (auto-installs all required MCPs)
cpskill install binder_design_afcycdesign

# Launch Claude Code and run the skill
claude
> /binder-design-afcycdesign
```

Claude prompts you for the target structure, hotspot residues and binder length, then runs the pipeline and reports the ranked designs.
