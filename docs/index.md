# PyConflict

**Check before you install — so AI agents (and you) stop breaking the venv.**

`check-add` wraps the same full dependency resolution as `uv pip install --dry-run`
(preferred) or `pip install --dry-run --report`, then returns a clear human summary
and stable JSON agents can gate on.

## Why PyConflict?

AI tools often run `pip install` without a dry-run. The install can “succeed” while
downgrading or uninstalling packages you need. PyConflict surfaces the resolver plan
*before* anything changes.

```bash
pip install pyconflict
pyconflict check-add pyopenssl==23.0.0
```

Example (env already has a newer `cryptography`):

```text
✓ Safe to add pyOpenSSL==23.0.0

Would install:
  + cryptography==39.0.2
  + pyopenssl==23.0.0

Caveats:
  ℹ Resolver would uninstall: cryptography==44.0.0

Resolver: uv
```

## Quick start

```bash
pip install pyconflict
pyconflict check-add requests
pyconflict check-add django==3.2 --json
```

- [Installation](installation.md)
- [Quickstart](quickstart.md)
- [CLI reference](cli-reference.md)
- [FAQ](faq.md)
- [Agent demo](https://github.com/alimoradi296/PyConflict/tree/main/examples/agent-gate-demo)

## Agent integrations

- **Cursor** — copy `.cursor/rules/pyconflict.mdc`
- **Claude Code** — MCP tool `check_before_install` + project snippet

See the [GitHub README](https://github.com/alimoradi296/PyConflict#readme) for setup steps.
