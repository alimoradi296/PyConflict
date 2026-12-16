# Launch draft (Phase 3)

Public post may already be live — keep this as the canonical copy for replies / cross-posts.

## HN title (show)

**Stop AI coding agents from breaking your Python env (PyConflict 2.1.0)**

## First comment skeleton

PyConflict wraps the same dry-run as `uv pip install --dry-run` / `pip install --dry-run --report`, then gives humans and agents a stable JSON answer before anything is installed.

```bash
pip install pyconflict==2.1.0
pyconflict check-add django --json
```

- `0` = safe (see `plan` for what would change)
- `1` = resolution failed (`resolution_error`)

MCP: `check_before_install`. Demo: [agent-gate-demo](https://github.com/alimoradi296/PyConflict/tree/main/examples/agent-gate-demo).

**Not** a new solver — a thin gate + agent rules.

## Subreddits / communities

- r/Python, r/cursor, local Discord — after 3 real quotes in `phase-2-validation.md`

## Issue template

Ask reporters to use **Check-add vs uv/pip dry-run mismatch** if parity breaks.