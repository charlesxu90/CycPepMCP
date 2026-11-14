---
title: Workflows
layout: default
nav_order: 5
has_children: true
---

# Workflow Skills

A workflow skill is a Markdown protocol that Claude Code follows, calling several MCP servers in sequence and carrying the outputs of one stage into the next.

## Available workflows

| Skill | Required MCPs | Description |
|-------|---------------|-------------|
| [RFpeptides]({{ site.baseurl }}/workflows/rfpeptides) | rfpeptides_mcp, proteinmpnn_mcp, rosetta_kic_mcp, afcycdesign_mcp | Full five-stage protocol: backbone generation, iterative sequence design, DL validation, physics filtering, clustering |
| [AfCycDesign]({{ site.baseurl }}/workflows/afcycdesign) | afcycdesign_mcp | Seven-stage AF2-guided binder optimisation with unbiased re-prediction |
| [HELM-GPT]({{ site.baseurl }}/workflows/helmgpt) | helm_gpt_mcp, boltz_mcp, alphafold3_mcp, gnina_mcp | RL co-optimisation of affinity and permeability over macrocycles with non-canonical residues |

## Which one to use

| | RFpeptides | AfCycDesign | HELM-GPT |
|---|---|---|---|
| **Starting point** | Target structure | Target structure | Target sequence or structure |
| **Chemistry** | Canonical L-amino acids | Canonical L-amino acids | Non-canonical, N-methylated, D-amino acids |
| **Optimises** | Interface geometry and energy | AF2 confidence | Affinity and permeability jointly |
| **GPU cost** | Highest — diffusion plus four design rounds | Moderate | Moderate; RL on CPU-scale models, GPU for evaluation |
| **Best for** | A structured epitope you want a tight binder against | A fast first pass over many targets or lengths | An intracellular target where permeability decides viability |

## How skills work

1. **Install** with `cpskill install <name>` — this also installs every MCP the skill requires
2. **Invoke** it in Claude Code as a slash command, e.g. `/binder-design-rfpeptides`
3. **Claude executes** the stages, submitting jobs and polling them to completion
4. **Results** land in a results directory with a summary CSV and publication-quality figures

Skills are installed to `.claude/commands/` as slash commands and `.claude/skills/` as Claude Code skills. The required MCPs are declared in `src/skill/configs.yaml`.

```bash
cpskill avail                              # list skills
cpskill info binder_design_rfpeptides      # steps, required MCPs, install status
cpskill install binder_design_rfpeptides   # install skill + MCPs
cpskill execute binder_design_rfpeptides   # step-by-step guidance
```

## Writing your own

```bash
cpskill create init my_workflow            # scaffold
cpskill create add-step my_workflow        # add a step
cpskill create list-steps my_workflow      # review
cpskill create generate my_workflow        # emit the skill Markdown
```
