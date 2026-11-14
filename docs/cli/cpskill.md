---
title: cpskill
layout: default
parent: CLI Reference
nav_order: 2
---

# cpskill — workflow skill management
{: .no_toc }

## Table of contents
{: .no_toc .text-delta }

1. TOC
{:toc}

---

## Commands

| Command | Purpose |
|---------|---------|
| `avail` | Show all available skills |
| `status` | Show installation status for all skills |
| `info` | Show a skill's details and required MCPs |
| `install` | Install a skill and its required MCP servers |
| `uninstall` | Remove a skill and clean up its MCPs |
| `execute` | Step-by-step guidance through an installed skill |
| `create` | Create new skills interactively |

## avail

```bash
cpskill avail
```

```
Available Skills:
============================================================
  binder_design_afcycdesign      Design cyclic peptide binders using AfCycDesign...
  binder_design_helmgpt          Macrocyclic peptide binder design with HELM-GPT...
  binder_design_rfpeptides       Cyclic peptide binder design with the full RFpeptides...
```

## info

```bash
cpskill info binder_design_helmgpt
```

Prints the description, the skill file path, the installation status, the slash command it registers, and each required MCP with a tick or dash for whether it is registered.

## install

```bash
cpskill install binder_design_rfpeptides
```

Installs every required MCP, then copies the skill into `.claude/commands/` (as a slash command) and `.claude/skills/` (as a Claude Code skill). The slash command is the skill name with underscores replaced by hyphens, e.g. `/binder-design-rfpeptides`.

## uninstall

```bash
cpskill uninstall binder_design_rfpeptides
```

Removes the skill files and offers to clean up the MCPs it brought in.

## execute

```bash
cpskill execute binder_design_rfpeptides
```

Walks through the protocol step by step in the terminal — useful for reviewing what a skill will do before handing it to Claude Code.

## create

Build a new skill from a sequence of steps:

```bash
cpskill create init my_workflow           # scaffold a new skill
cpskill create add-step my_workflow       # add a step interactively
cpskill create list-steps my_workflow     # review the defined steps
cpskill create generate my_workflow       # emit the skill Markdown
cpskill create from-steps my_workflow     # create directly from step definitions
```

Register the result by adding an entry to `src/skill/configs.yaml` with its `description`, `file_path` and `required_mcps`.
