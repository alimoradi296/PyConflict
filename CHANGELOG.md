# Changelog

This file records changes confirmed in the repository and release index.

## [2.1.0] - 2026-12-01

### Added
- `check-add` uses a full resolver dry-run via `uv pip install --dry-run` (preferred) or `pip install --dry-run --report`.
- JSON output fields `resolver`, `plan`, and `resolution_error`; schema at `docs/check-add-response.schema.json`.
- MCP tool `check_before_install` (alias for package check with resolver-aware JSON).
- Cursor rule template `.cursor/rules/pyconflict.mdc` and demo `examples/agent-gate-demo/`.
- Claude Code instructions snippet in `claude-integration/CLAUDE.md.snippet`.

### Changed
- `check-add` no longer relies on direct-dependency metadata alone; safe/conflict follows the resolver.
- README positions PyConflict as a wrapper around `uv`/`pip` resolve, not a custom solver.

### Fixed
- `uv` dry-run plan parsing reads install lines from stderr (uv writes plans there).

### Verification
- Unit tests, MCP tests, resolver dry-run integration test, and CI lint passed on the 2.1.0 release branch before merge.

## [2.0.0] - 2026-11-23

### Added
- `check-env` checks installed distribution requirements for missing or incompatible dependencies.
- `batch-check` checks package names and exact `==` pins, with a status and exit code for each result.
- PEP 508 environment markers are evaluated by `check-add` for the current Python version and platform.
- Stable-version lookup filters releases by `Requires-Python` when a Python version is supplied.
- `team-check` compares the installed package set with an explicitly configured Redis baseline. Saving a baseline is opt-in.
- Cursor and MCP integration instructions now match the current CLI. A VS Code extension source package is included with local VSIX build instructions.

### Changed
- The CLI version is read from package metadata.
- `check-add` no longer reports an uncalibrated confidence score.

### Fixed
- `check-env` no longer reports a clean environment without checking dependencies.
- `batch-check` rejects unsupported ranges, extras, and markers.
- The unsupported `check-add --deep` option and its misleading confidence adjustment were removed.
- Conflict suggestions now compare installed versions with parsed constraint bounds.
- Package and CLI versions are aligned at `2.0.0`.
- Optional dependency metadata uses the valid PEP 621 table structure.

### Verification
- 45 core unit tests and 8 MCP tests including a real stdio handshake passed locally; 42 PyPI integration tests and one live Redis service test also passed locally.
- The full GitHub Actions release run passed on Python 3.8–3.12, MCP stdio, Redis, PyPI integration, VS Code build, lint, and distribution checks.
- The Redis adapter passed a live Redis service check for round trips, TTL, workspace isolation, and clearing.
- VS Code 2.0.0 was packaged, installed in an isolated profile, and activated in an Extension Development Host.
- The release wheel and its dependencies were installed in a clean sample project's virtual environment, and the Cursor rules and CLI command were checked there. Cursor IDE rule loading remains unverified because the IDE is not installed on the host.
- Black, Ruff, and mypy passed.
- The VS Code extension type check and VSIX packaging passed; npm audit found no vulnerabilities.
- Core wheel and source distribution, plus the MCP wheel, built locally. The core wheel installed and its metadata reports `Requires-Python: >=3.8` and `License: MIT`.
- The core build pins setuptools below 77 to avoid the PEP 639 warning on the supported Python 3.8 build path; the MCP package uses the SPDX form on its Python 3.11+ build path.
- Twine validation passed for the core wheel and source distribution.
- The `v2.0.0` tag published the core wheel and source distribution to PyPI through Trusted Publishing.
- A fresh virtual environment installed `pyconflict==2.0.0` from PyPI and passed `pyconflict --version` and `pyconflict --help`.
