---
title: Quick Start
layout: default
nav_order: 3
---

# Quick Start
{: .no_toc }

## Table of contents
{: .no_toc .text-delta }

1. TOC
{:toc}

---

## Option A — Workflow skills (recommended)

A skill is a Markdown protocol that Claude Code follows, calling the MCP servers it needs at each step.

```bash
# Install a workflow — this also installs every MCP it requires
cpskill install binder_design_afcycdesign

# Launch Claude Code and run the skill
claude
> /binder-design-afcycdesign
```

Claude asks for the inputs it needs (target PDB, chain, hotspot residues, binder length, number of designs) and runs the protocol, polling each job until it finishes.

### Available skills

| Skill | Slash command | Required MCPs |
|-------|---------------|---------------|
| [`binder_design_rfpeptides`]({{ site.baseurl }}/workflows/rfpeptides) | `/binder-design-rfpeptides` | rfpeptides_mcp, proteinmpnn_mcp, rosetta_kic_mcp, afcycdesign_mcp |
| [`binder_design_afcycdesign`]({{ site.baseurl }}/workflows/afcycdesign) | `/binder-design-afcycdesign` | afcycdesign_mcp |
| [`binder_design_helmgpt`]({{ site.baseurl }}/workflows/helmgpt) | `/binder-design-helmgpt` | helm_gpt_mcp, boltz_mcp, alphafold3_mcp, gnina_mcp |

```bash
cpskill avail                              # list skills
cpskill info binder_design_rfpeptides      # show the steps and required MCPs
cpskill execute binder_design_rfpeptides   # step-by-step guidance outside Claude Code
```

## Option B — Individual MCPs

You do not need a skill. Install one MCP and talk to it directly from Claude Code.

```bash
cpmcp install boltz_mcp
claude
> Predict the structure of this cyclic peptide with Boltz and report the confidence.
```

GPU-heavy MCPs share the same asynchronous job pattern: a `submit_*` tool returns a `job_id`, `get_job_status(job_id)` polls it, and `get_job_result(job_id)` collects the output. Each server runs one GPU job at a time through a FIFO queue, so a long job blocks the ones behind it.

## A worked example — MDM2 binder

The repository ships target structures and ready-made configurations for eight binder targets.

```bash
# Install the MCPs for the AfCycDesign route
cpskill install binder_design_afcycdesign

# The target and its configuration are included
ls examples/binder_mdm2/
# 4HFZ_MDM2.pdb  afcycdesign_config.md  rfpeptides_config.md

claude
> /binder-design-afcycdesign
```

MDM2 hotspot residues for the p53-binding cleft: `54, 56, 58, 61, 67, 96, 99, 100`.

### Bundled targets

| Directory | Target | Configurations |
|-----------|--------|----------------|
| `examples/binder_mdm2/` | MDM2 (4HFZ) | AfCycDesign, RFpeptides |
| `examples/binder_mcl1/` | MCL1 (2PQK) | AfCycDesign, RFpeptides |
| `examples/binder_pdl1/` | PD-L1 (5IUS) | RFpeptides |
| `examples/binder_gabarap/` | GABARAP (1KOT) | RFpeptides |
| `examples/binder_rbta/` | RbtA | RFpeptides |
| `examples/binder_bclxl/` | Bcl-xL (1G5J) | AfCycDesign |
| `examples/binder_pcsk9/` | PCSK9 (3P5C) | AfCycDesign |
| `examples/binder_xiap/` | XIAP (1G73) | AfCycDesign |
| `examples/co_opt_kras_kd_perm/` | KRAS-G12D | HELM-GPT co-optimisation |
| `examples/co_opt_mdm2p53_kd_perm/` | MDM2/p53 | HELM-GPT co-optimisation |
| `examples/co_opt_pd1pdl1_kd_perm/` | PD-1/PD-L1 | HELM-GPT co-optimisation |

## Managing MCPs

```bash
cpmcp avail                  # all available MCPs
cpmcp avail --local          # in-house tool-MCPs only
cpmcp avail --public         # public MCPs only
cpmcp search permeability    # search by name or description
cpmcp info boltz_mcp         # runtime, path, cache subpaths, docker image
cpmcp status                 # installed and registered status
cpmcp uninstall boltz_mcp    # unregister (add --remove-files to delete)
```

See the [CLI reference]({{ site.baseurl }}/cli/) for every command and flag.
