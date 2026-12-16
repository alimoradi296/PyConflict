# PyConflict

[![CI](https://github.com/alimoradi296/PyConflict/workflows/CI/badge.svg)](https://github.com/alimoradi296/PyConflict/actions)
[![PyPI version](https://img.shields.io/pypi/v/pyconflict.svg)](https://pypi.org/project/pyconflict/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Check before you install — so AI agents (and you) stop breaking the venv.**

`check-add` wraps the same full dependency resolution as `uv pip install --dry-run`
(preferred) or `pip install --dry-run --report`, then returns a clear human summary
and stable JSON agents can gate on.

One question: **Will adding this package break or rewrite my environment?**

```bash
pip install pyconflict
pyconflict check-add pyopenssl==23.0.0
```

## Why not just run `uv` / `pip` dry-run?

You can. PyConflict is the thin gate around that resolve:

| | Raw `uv`/`pip` dry-run | PyConflict |
|---|---|---|
| Full resolve | Yes | Same resolve |
| Human summary + plan / caveats | Noisy logs | Clear `Would install` / `Caveats` |
| Stable JSON + exit codes for agents | Parse stderr yourself | `0` safe, `1` conflict |
| Cursor / Claude “don’t install until safe” | DIY | Copy-paste rule + MCP tool |

It is **not** a new solver. If the resolver would upgrade, downgrade, or uninstall
something, you see that *before* anything changes.

## Try it (30 seconds)

```bash
pip install pyconflict
# Prefer faster checks:
#   curl -LsSf https://astral.sh/uv/install.sh | sh

pyconflict check-add requests          # safe add
pyconflict check-add requests --json   # agent output
```

**Demo agents care about** — env has `cryptography==44`, you ask to add old `pyopenssl`:

```text
$ pyconflict check-add pyopenssl==23.0.0
✓ Safe to add pyOpenSSL==23.0.0

Would install:
  + cryptography==39.0.2
  + pyopenssl==23.0.0

Caveats:
  ℹ Resolver would uninstall: cryptography==44.0.0
  ℹ Resolver would install 2 packages (including 1 dependencies)

Resolver: uv
```

Install would “succeed” and silently downgrade cryptography. An agent that only
runs `pip install` never warns you. PyConflict surfaces the plan first.

Reproducible script: [`examples/agent-gate-demo/`](examples/agent-gate-demo/) (`./run-demo.sh`).

## Use it with AI coding tools

### Cursor

Copy [`.cursor/rules/pyconflict.mdc`](.cursor/rules/pyconflict.mdc) into your project.

Rule: **no `pip` / `uv` install until `check-add` or MCP returns safe.**

### Claude Code (MCP)

1. Install the MCP server: [`pyconflict-mcp/docs/claude-code-setup.md`](pyconflict-mcp/docs/claude-code-setup.md)
2. Paste [`claude-integration/CLAUDE.md.snippet`](claude-integration/CLAUDE.md.snippet) into your project `CLAUDE.md`
3. Prefer MCP tool **`check_before_install`**

```bash
pyconflict check-add <package> --json
# exit 0 = safe (read plan + caveats)
# exit 1 = conflict (read resolution_error)
```

JSON schema: [`docs/check-add-response.schema.json`](docs/check-add-response.schema.json).

## Commands

```bash
pyconflict check-add <package>           # latest, or name==version
pyconflict check-add django==3.2 --json
pyconflict stable pandas                 # latest non-prerelease
pyconflict stable numpy --python-version 3.8
pyconflict check-env --json              # installed env health
pyconflict batch-check -p django -p "requests==2.31.0" --json
```

**`check-add` exit codes:** `0` safe · `1` conflict · `2` not found · `4` repo error · `5` unexpected

### Optional team baseline

Needs Redis: `pip install ".[team]"`, then `PYCONFLICT_WORKSPACE_ID` +
`PYCONFLICT_REDIS_URL`. Compare with `pyconflict team-check`; save with
`pyconflict team-check --set-standard`.

## Current limits

- One requirement per `check-add` (name or `==` pin). Extras like `pkg[security]` are not supported yet.
- `batch-check` accepts names and exact `==` pins only (no ranges / markers).
- Public PyPI only — no private indexes yet.
- Install `uv` on PATH for faster checks; `pip` is used automatically when `uv` is missing.
- Build/compile failures are outside the metadata resolve (same as raw dry-run).

## FAQ

**How is this different from `pip check`?**  
`pip check` runs after install. PyConflict runs a dry-run resolve *before* you change the env.

**Does it check transitive deps?**  
Yes for `check-add` — same full resolve as `uv`/`pip` dry-run, not direct-metadata-only.

**Can it auto-fix conflicts?**  
No. It reports the plan and suggestions; you (or the agent) decide.

**Does it replace Poetry / pip-tools / uv?**  
No. It is a safety gate beside your installer, especially useful when an agent proposes packages.

**Private PyPI?**  
Not yet.

## Development

```bash
git clone https://github.com/alimoradi296/PyConflict.git
cd PyConflict
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest tests/unit
black --check src tests && ruff check src tests && mypy src
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md). Architecture notes live under `src/pyconflict/` (clean layering: domain → application → infrastructure → CLI).

## Links

- **PyPI**: https://pypi.org/project/pyconflict/
- **Changelog**: [CHANGELOG.md](CHANGELOG.md)
- **Issues**: https://github.com/alimoradi296/PyConflict/issues
- **License**: [MIT](LICENSE)
