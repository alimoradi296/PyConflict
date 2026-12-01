# Phase 2 — soft validation log

Use this while sharing PyConflict 2.1.0 with ~10 people in Cursor / Claude Code circles.

## Success criteria

- At least **5 outsiders** run a real `check-add` or MCP `check_before_install`
- Top **2 friction points** identified and fixed before public launch

## Tracker

| # | Who / channel | Installed? | First check worked? | Drop-off / confusion | Quote? |
|---|---------------|------------|---------------------|------------------------|--------|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| … | | | | | |

## Ask them to try

```bash
pip install pyconflict==2.1.0
pyconflict check-add requests --json
```

With agents: copy `.cursor/rules/pyconflict.mdc` or MCP `check_before_install`.

Demo: `examples/agent-gate-demo/run-demo.sh`

## Friction backlog

| Priority | Issue | Owner | Status |
|----------|-------|-------|--------|
| | | | |