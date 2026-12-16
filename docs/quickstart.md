# Quick Start

## Install

```bash
pip install pyconflict
# Optional but recommended for faster checks:
#   curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Check before install

```bash
pyconflict check-add requests
pyconflict check-add django==3.2
```

Safe add (example):

```text
✓ Safe to add idna==3.22

Resolver: uv
```

Add that would change other packages (caveats — still exit `0`, but show the plan):

```text
✓ Safe to add pyOpenSSL==23.0.0

Would install:
  + cryptography==39.0.2
  + pyopenssl==23.0.0

Caveats:
  ℹ Resolver would uninstall: cryptography==44.0.0

Resolver: uv
```

Resolution failure → exit `1` with `resolution_error` in JSON / human text.

## JSON for agents

```bash
pyconflict check-add requests --json
```

```json
{
  "status": "safe",
  "exit_code": 0,
  "package": { "name": "idna", "version": "3.22" },
  "resolver": "uv",
  "plan": { "install": [], "uninstall": [] },
  "conflicts": [],
  "suggestions": [],
  "caveats": []
}
```

Schema: [`check-add-response.schema.json`](check-add-response.schema.json).

Exit codes: `0` safe · `1` conflict · `2` not found · `4` repo error · `5` unexpected.

## Other commands

```bash
pyconflict stable pandas
pyconflict stable numpy --python-version 3.8
pyconflict check-env --json
pyconflict batch-check -p django -p "requests==2.31.0" --json
```

## Wire into Cursor / Claude

1. Cursor: copy `.cursor/rules/pyconflict.mdc`
2. Claude Code: MCP `check_before_install` + snippet in `claude-integration/`
3. Demo: `examples/agent-gate-demo/run-demo.sh`

See the [FAQ](faq.md) and [CLI reference](cli-reference.md).
