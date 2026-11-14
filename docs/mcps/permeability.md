---
title: Permeability
layout: default
parent: MCP Catalog
nav_order: 6
---

# Permeability MCPs

Predict membrane permeability — the property that decides whether a macrocycle can reach an intracellular target.

| MCP | Runtime | Description |
|-----|---------|-------------|
| `cpmp_mcp` | docker | Cyclic peptide membrane permeability with a MAT deep-learning model |
| `cycpeptmp_mcp` | python | Multi-level feature permeability prediction with data augmentation |
| `multicycgt_mcp` | uv | GCN + Transformer multimodal permeability model |
| `multicycpermea_mcp` | uv | Multimodal permeability prediction from images and SMILES |
| `pharmpapp_mcp` | uv | Permeability across Caco-2, RRCK and PAMPA assays |

## Install

```bash
cpmcp install pharmpapp_mcp      # uv, no GPU
cpmcp install multicycgt_mcp

cd tool-mcps/cpmp_mcp && docker build -t cpmp_mcp:latest . && cd ../..
cpmcp install cpmp_mcp
```

## Choosing a model

The five models differ in what they take as input and what they were trained on, so they are not interchangeable:

| Input | MCPs |
|-------|------|
| SMILES only | `cpmp_mcp`, `multicycgt_mcp`, `cycpeptmp_mcp` |
| SMILES + rendered structure images | `multicycpermea_mcp` |
| Per-assay prediction (Caco-2 / RRCK / PAMPA) | `pharmpapp_mcp` |

Values are reported as log *P*<sub>app</sub> in log cm/s, where higher is more permeable. The [HELM-GPT workflow]({{ site.baseurl }}/workflows/helmgpt) uses a random-forest permeability model as half of its RL reward and treats **> −6.0 log cm/s** as the pass gate.

{: .warning }
> Permeability predictors are trained on published macrocycle panels that are small and chemically narrow. Treat a prediction as a ranking signal within one campaign, not as an absolute assay readout.
