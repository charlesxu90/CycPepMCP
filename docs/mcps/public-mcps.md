---
title: Public MCPs
layout: default
parent: MCP Catalog
nav_order: 8
---

# Public MCPs

Community-maintained servers for databases, literature and visualisation. They are cloned into `tool-mcps/public/` and registered the same way as the in-house MCPs.

| MCP | Runtime | Description | Source |
|-----|---------|-------------|--------|
| `pdb` | node | Protein Data Bank structures | [PDB-MCP-Server](https://github.com/Augmented-Nature/PDB-MCP-Server) |
| `uniprot` | node | UniProt protein database, 26 bioinformatics tools | [UniProt-MCP-Server](https://github.com/Augmented-Nature/Augmented-Nature-UniProt-MCP-Server) |
| `alphafold-db` | node | AlphaFold Protein Structure Database | [AlphaFold-MCP-Server](https://github.com/Augmented-Nature/AlphaFold-MCP-Server) |
| `ncbi-datasets` | node | NCBI Datasets API, 31 tools | [NCBI-Datasets-MCP-Server](https://github.com/Augmented-Nature/NCBI-Datasets-MCP-Server) |
| `open-targets` | node | Gene–drug–disease associations | [OpenTargets-MCP-Server](https://github.com/Augmented-Nature/OpenTargets-MCP-Server) |
| `protein-atlas` | node | Human Protein Atlas data | [ProteinAtlas-MCP-Server](https://github.com/Augmented-Nature/ProteinAtlas-MCP-Server) |
| `pubmed` | python | Search and analyse PubMed articles | [PubMed-MCP-Server](https://github.com/JackKuo666/PubMed-MCP-Server) |
| `arxiv` | python | Search and retrieve arXiv papers | [arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server) |
| `biomedical` | python | Clinical trials, literature, genomic variants | [biomcp](https://github.com/genomoncology/biomcp) |
| `pymol` | python | Drive PyMOL from an agent | [pymol-mcp](https://github.com/vrtejus/pymol-mcp) |

## Install

```bash
cpmcp avail --public
cpmcp install pdb
cpmcp install uniprot
```

Node MCPs need `npm` on your PATH; `cpmcp install` runs `npm install && npm run build` in the cloned repository.

{: .note }
> These servers are maintained outside this project. Their tool names and behaviour can change independently of CycPepMCP releases, and they reach external APIs over the network — which matters on compute nodes without internet access.
