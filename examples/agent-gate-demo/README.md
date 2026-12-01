# Agent gate demo (< 30s)

Shows why agents should call PyConflict before `pip install`.

## Setup

```bash
./run-demo.sh
```

Or manually: create a venv, `pip install -e ../..`, then run the sections in `run-demo.sh`.

## What the demo shows

1. **`pip install -r requirements-impossible.txt` fails** — two pins that cannot coexist (`cryptography==3.4.8` + `pyopenssl==23.0.0`).
2. **`pyconflict check-add pyopenssl==23.0.0`** — resolver dry-run succeeds but lists **caveats** (e.g. would uninstall/upgrade `cryptography`). Agents should show the plan before running `pip install`.
3. **`check-add idna`** — uncomplicated safe add.

## Cursor / MCP

1. Add the MCP server from `pyconflict-mcp/README.md`.
2. Copy `.cursor/rules/pyconflict.mdc` into your project.
3. Ask the agent to add `pyopenssl` — it should call `check_before_install` first and refuse a broken install.