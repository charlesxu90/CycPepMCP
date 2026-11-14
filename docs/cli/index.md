---
title: CLI Reference
layout: default
nav_order: 6
has_children: true
---

# CLI Reference

CycPepMCP provides two command-line tools.

| Command | Purpose |
|---------|---------|
| [`cpmcp`]({{ site.baseurl }}/cli/cpmcp) | MCP server management — install, register, status, cache, create |
| [`cpskill`]({{ site.baseurl }}/cli/cpskill) | Workflow skill management — install, execute, create |

Both are installed by `pip install -e .` and accept `--version` and `--help` at any level:

```bash
cpmcp --help
cpmcp install --help
cpskill create --help
```
