---
title: cpmcp
layout: default
parent: CLI Reference
nav_order: 1
---

# cpmcp — MCP management
{: .no_toc }

## Table of contents
{: .no_toc .text-delta }

1. TOC
{:toc}

---

## Commands

| Command | Purpose |
|---------|---------|
| `avail` | Show all available MCP servers |
| `install` | Install one or more MCPs and register them with Claude Code |
| `uninstall` | Unregister one or more MCPs |
| `status` | Show downloaded and installed status |
| `info` | Show details for one MCP |
| `search` | Search MCPs by name or description |
| `cache` | Show cache directory information |
| `create` | Create an MCP server from a GitHub repository or local code |
| `sync` | Synchronise the registry with the filesystem |

## avail

```bash
cpmcp avail              # all MCPs
cpmcp avail --local      # in-house tool-MCPs only (28)
cpmcp avail --public     # public MCPs only (10)
```

## install

```bash
cpmcp install rfpeptides_mcp                 # install and register
cpmcp install boltz_mcp gnina_mcp            # several at once
cpmcp install boltz_mcp --no-register        # install without registering
cpmcp install boltz_mcp --cli gemini         # register with the Gemini CLI instead
```

What it does depends on the runtime: a `uv` virtualenv, a Docker image (local build preferred, GHCR pull as fallback), or the MCP's `quick_setup.sh` for conda-based servers. Cache directories are created at this point.

## uninstall

```bash
cpmcp uninstall boltz_mcp                    # unregister only
cpmcp uninstall boltz_mcp --remove-files     # also delete the installed files
```

## status

```bash
cpmcp status              # cached status (5-minute TTL)
cpmcp status --refresh    # force a fresh check
```

Status is cached in `tool-mcps/mcp.status` with file locking, so repeated `docker image inspect` calls do not slow down parallel installs.

## info

```bash
cpmcp info afcycdesign_mcp
```

Shows the runtime, installation path, server command, Docker image, and the cache subpaths and container mount points.

## search

```bash
cpmcp search permeability
cpmcp search alphafold
```

## cache

```bash
cpmcp cache
```

Prints the cache root (`$MACROMNEX_CACHE`, default `~/.macromnex/cache`) and the per-MCP `data/` and `model/` subpaths.

## create

Build a new MCP server from an existing repository through an eight-step, Claude-powered pipeline: set up the project, clone the repository, create the environment and scan use cases, execute them with automated debugging, write reusable function scripts, wrap the tools in a FastMCP server, test the Claude and Gemini integrations, and emit a README plus `quick_setup.sh`.

```bash
cpmcp create -g https://github.com/user/repo -d tool-mcps/my_mcp
cpmcp create -l /path/to/local/repo -d tool-mcps/my_mcp
cpmcp create -g https://github.com/user/repo -d tool-mcps/my_mcp \
    -u "structure prediction, sequence design"
cpmcp create -g https://github.com/user/repo -d tool-mcps/my_mcp --runtime uv
cpmcp create -l /path/to/repo -d tool-mcps/my_mcp -r 3     # rerun from step 3
```

| Option | Meaning |
|--------|---------|
| `-g, --github-url` | Repository to clone |
| `-l, --local-repo-path` | Local repository instead of a clone |
| `-d, --mcp-dir` | Target directory (required) |
| `-u, --use-case-filter` | Focus on particular use cases |
| `-k, --api-key` | API key; the Claude CLI is used by default |
| `-r, --rerun-from-step` | Force a rerun from step 1–8 |
| `--runtime` | `uv`, `conda` or `auto` |

Progress is checkpointed with marker files in `.pipeline/`, so a run can resume from any step.

## sync

```bash
cpmcp sync
```

Reconciles the registry in `src/cycpep_mcp/configs/mcps.yaml` with what is actually on disk.
