---
title: Molecular Dynamics
layout: default
parent: MCP Catalog
nav_order: 5
---

# Molecular Dynamics MCPs

Simulate conformational dynamics and estimate binding free energies.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `gromacs_mcp` | docker | GROMACS molecular dynamics simulations |
| `amber_mcp` | docker | Amber MD simulations and free-energy calculations |

## Install

```bash
cd tool-mcps/gromacs_mcp && docker build -t gromacs_mcp:latest . && cd ../..
cpmcp install gromacs_mcp
```

## When to use them

MD is the expensive end of the funnel. Both MCPs are intended for the handful of designs that already survive structural and physics filtering — conformational stability of the macrocycle, solvent-exposed hydrogen bonding, and MM/PBSA-style free-energy estimates on a shortlist.

Neither is part of the three bundled workflow skills, which stop at docking and composite scoring.

{: .note }
> These are long jobs on a single-job FIFO queue. Submitting an MD run blocks every other job on that server until it finishes; run it on its own server instance if you need the GPU for anything else.
