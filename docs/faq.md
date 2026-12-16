# Frequently Asked Questions

## General

### What is PyConflict?

A safety gate before install. `check-add` runs the same full dependency resolution as
`uv pip install --dry-run` (preferred) or `pip install --dry-run --report`, then returns
a human summary and stable JSON for agents.

### How is this different from `pip check`?

| | PyConflict | `pip check` |
|---|---|---|
| When | Before install (dry-run) | After install |
| Full resolve plan | Yes (`Would install` / caveats) | No |
| JSON + exit codes for agents | Yes | No |

### Why not just run `uv` / `pip` dry-run myself?

You can. PyConflict wraps that resolve with clearer output, stable JSON, exit codes,
and copy-paste Cursor / Claude rules so agents check *before* installing.

### Is it free?

Yes — MIT license.

## Accuracy and scope

### Does it check transitive dependencies?

Yes for `check-add`. It is not a shallow “direct deps only” metadata scan; it follows
the resolver’s dry-run plan (installs, uninstalls, resolution failures).

### How accurate is it?

Parity with the underlying `uv`/`pip` dry-run. We have not published a separate labeled
accuracy benchmark. If dry-run and PyConflict disagree, file an issue with the
[resolver-mismatch](https://github.com/alimoradi296/PyConflict/issues/new/choose) template.

### Why can status be `safe` but still scary?

The resolver may succeed while **downgrading or uninstalling** packages. Those show up
under **Caveats** / `plan.uninstall`. Agents should show the plan to the user before
running `pip install`.

### Does “safe” guarantee `pip install` succeeds?

No. Metadata resolve can succeed while wheels fail to build, or network/index issues
occur. Same limits as raw dry-run.

### Does it check extras (`pkg[security]`)?

Not yet. `check-add` accepts a package name or an exact `==` pin.

### Private indexes?

Not supported yet — public PyPI only.

## Usage

### Does PyConflict modify my environment?

No. It only dry-runs. It never installs or uninstalls packages for you.

### Offline?

Needs network for resolve / PyPI (unless everything is already cached by the resolver
tooling). Package metadata cache under `~/.pyconflict/cache/` may speed repeated lookups.

```bash
rm -rf ~/.pyconflict/cache/
# or: PYCONFLICT_NO_CACHE=1
```

### Python versions?

Python 3.8+ (see package classifiers). Prefer `uv` on PATH for faster checks.

### Conda?

It can dry-run against a conda env’s installed set for PyPI packages, but it does not
understand conda channels.

### Can it auto-fix conflicts?

No — by design. It reports the plan and suggestions; you decide.

### Does it replace Poetry / pip-tools / uv?

No. Use it as a gate beside your installer, especially when an AI agent proposes packages.

## Agents and CI

### Cursor

Copy [`.cursor/rules/pyconflict.mdc`](https://github.com/alimoradi296/PyConflict/blob/main/.cursor/rules/pyconflict.mdc)
into the project. Rule: no install until `check-add` / MCP returns safe.

### Claude Code

Install the MCP server (`pyconflict-mcp`), paste the Claude snippet, prefer tool
`check_before_install`. See the repo README.

### CI

Gate PRs that change requirements by running `pyconflict check-add` / `batch-check`
and failing on exit code `1`. Keep the check in the same environment you would install into.

## Troubleshooting

### Resolver is slow

Install `uv`. PyConflict falls back to `pip` when `uv` is missing.

### Exit codes

- `0` — safe (still read caveats / plan)
- `1` — conflict / resolution failed
- `2` — package not found
- `4` — repository error
- `5` — unexpected error
