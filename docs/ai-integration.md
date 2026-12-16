# AI tool integration

PyConflict is meant to sit **in front of** agent-driven installs: same resolve as
`uv`/`pip` dry-run, stable JSON, exit codes agents can gate on.

## Cursor (1 minute)

Copy [`.cursor/rules/pyconflict.mdc`](https://github.com/alimoradi296/PyConflict/blob/main/.cursor/rules/pyconflict.mdc)
into your project.

Rule: do not run `pip` / `uv` install until `pyconflict check-add … --json` or MCP
`check_before_install` returns `status: safe`. Always surface `plan` and `caveats`
to the user (a “safe” resolve can still uninstall or downgrade packages).

## Claude Code (MCP)

1. Follow [`pyconflict-mcp/docs/claude-code-setup.md`](https://github.com/alimoradi296/PyConflict/blob/main/pyconflict-mcp/docs/claude-code-setup.md)
2. Paste [`claude-integration/CLAUDE.md.snippet`](https://github.com/alimoradi296/PyConflict/blob/main/claude-integration/CLAUDE.md.snippet) into project `CLAUDE.md`
3. Prefer tool **`check_before_install`**

## Any agent / script

```bash
pyconflict check-add <package> --json
echo $?   # 0 safe, 1 conflict
```

Schema: [check-add-response.schema.json](check-add-response.schema.json).

Important fields:

- `plan.install` / `plan.uninstall` — what the resolver would change
- `caveats` — human warnings (e.g. would uninstall X)
- `resolution_error` — when resolve fails (`status: conflict`)

## Demo

[`examples/agent-gate-demo/`](https://github.com/alimoradi296/PyConflict/tree/main/examples/agent-gate-demo) — `./run-demo.sh` (~20s).

## VS Code extension

Source package lives in `vscode-extension/` for local VSIX builds. Prefer Cursor rules
or MCP until you need IDE UI; the CLI/MCP path is the supported agent gate.
