# CLI Reference

```bash
pyconflict [OPTIONS] COMMAND [ARGS]...
```

Global: `--help`, `--version`.

## `check-add`

Full resolver dry-run (`uv` preferred, else `pip`) for one requirement.

```bash
pyconflict check-add PACKAGE [--version TEXT] [--json]
```

- `PACKAGE` — name, or `name==version` (exact pin)
- `--version` — alternate way to pin
- `--json` — agent-stable JSON (see [schema](check-add-response.schema.json))

**Exit codes:** `0` safe · `1` conflict · `2` not found · `4` repo error · `5` unexpected

Safe (no plan changes):

```text
✓ Safe to add idna==3.22

Resolver: uv
```

Safe with caveats (would change other packages — still exit `0`):

```text
✓ Safe to add pyOpenSSL==23.0.0

Would install:
  + cryptography==39.0.2
  + pyopenssl==23.0.0

Caveats:
  ℹ Resolver would uninstall: cryptography==44.0.0

Resolver: uv
```

JSON fields include `status`, `exit_code`, `package`, `resolver`, `plan`,
`conflicts`, `suggestions`, `caveats`, and `resolution_error` when the resolve fails.

Extras (`pkg[extra]`), version ranges, and markers on the CLI argument are not supported.

## `stable`

Latest non-prerelease version from PyPI metadata.

```bash
pyconflict stable PACKAGE [--python-version TEXT] [--json]
```

## `check-env`

Check requirements declared by installed distributions against the current environment
(PEP 508 markers for this interpreter).

```bash
pyconflict check-env [--json]
```

Exit `0` clean · `1` issues · `5` cannot analyze.

## `batch-check`

Check several package names or exact `==` pins.

```bash
pyconflict batch-check -p django -p "requests==2.31.0" [--json]
pyconflict batch-check --file packages.txt [--json]
```

Ranges, extras, and markers are rejected.

## `team-check`

Optional Redis baseline (install `.[team]`, set `PYCONFLICT_WORKSPACE_ID` and
`PYCONFLICT_REDIS_URL`).

```bash
pyconflict team-check
pyconflict team-check --set-standard   # opt-in write of current packages
```
