---
title: Other Tools
layout: default
parent: MCP Catalog
nav_order: 7
---

# Other Tools

| MCP | Runtime | Description |
|-----|---------|-------------|
| `cyclicpeptide_mcp` | python | Cyclic peptide drug design and virtual screening toolkit |
| `pepflow_mcp` | uv | Performance Estimation Problem workflow for optimisation analysis |

## Install

```bash
cpmcp install cyclicpeptide_mcp   # conda env via quick_setup.sh
cpmcp install pepflow_mcp         # uv
```

## cyclicpeptide_mcp

A general-purpose library wrapper: sequence and SMILES conversion, cyclisation handling, descriptor calculation and virtual-screening helpers. Useful for the preparation and bookkeeping steps around a design run — converting HELM to SMILES, counting heavy atoms, deduplicating a candidate set — rather than as a design engine in its own right.
