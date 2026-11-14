---
title: MCP Catalog
layout: default
nav_order: 4
has_children: true
---

# MCP Catalog
{: .no_toc }

CycPepMCP registers **38 MCP servers**: 28 in-house tool-MCPs and 10 public community servers.

---

## Quick reference

```bash
cpmcp avail             # List all available MCPs
cpmcp avail --local     # In-house tool-MCPs only
cpmcp avail --public    # Public MCPs only
cpmcp info <name>       # Runtime, path, cache subpaths, Docker image
cpmcp install <name>    # Install and register with Claude Code
cpmcp status            # Installed/registered status for all MCPs
```

## Runtime types

| Runtime | Install method | GPU | Count |
|---------|---------------|-----|-------|
| **docker** | Local `docker build` or pull from GHCR | Yes | 17 |
| **uv** | `uv` virtualenv created by `cpmcp install` | No | 6 |
| **python** | `quick_setup.sh` builds a conda env | No | 5 |

## Categories

| Category | MCPs | Description |
|----------|------|-------------|
| [Backbone Design]({{ site.baseurl }}/mcps/backbone-design) | 6 | Cyclic backbone generation and scaffold sampling |
| [Sequence Design]({{ site.baseurl }}/mcps/sequence-design) | 3 | Inverse folding and generative sequence models |
| [Structure Prediction]({{ site.baseurl }}/mcps/structure-prediction) | 5 | AlphaFold variants, HighFold, Boltz |
| [Docking & Physics]({{ site.baseurl }}/mcps/docking-physics) | 5 | Docking, interface scoring, Rosetta protocols |
| [Molecular Dynamics]({{ site.baseurl }}/mcps/molecular-dynamics) | 2 | GROMACS and Amber simulations |
| [Permeability]({{ site.baseurl }}/mcps/permeability) | 5 | Membrane permeability prediction |
| [Other Tools]({{ site.baseurl }}/mcps/other-tools) | 2 | Virtual screening and optimisation utilities |
| [Public MCPs]({{ site.baseurl }}/mcps/public-mcps) | 10 | Databases, literature and visualisation |

## The asynchronous job pattern

Every GPU-intensive MCP exposes the same interface:

```
submit_*(...)           -> job_id
get_job_status(job_id)  -> queued | running | completed | failed
get_job_result(job_id)  -> output paths and metrics
get_job_log(job_id)     -> stdout/stderr
cancel_job(job_id)
list_jobs()
```

Jobs are stored on disk with their metadata, logs and outputs. Each server runs **one GPU job at a time** through a FIFO queue, so a 90-minute RFdiffusion run blocks everything queued behind it on that server.
