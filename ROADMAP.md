# PyConflict roadmap

**Goal:** Make PyConflict useful enough that Python developers and AI coding
agents keep it in their workflow. GitHub stars and PyPI downloads follow that
usefulness. They are not the primary target.

**Product destination:** A trusted safety gate before install — same answer as
a real resolver (`uv` preferred, `pip` fallback), with agent-friendly JSON and
a clear human explanation.

**Current phase:** Fix the core promise (PMF sprint). Do not add surface area
until the check is trustworthy.

**Named anchor:** Hypothesis — AI coding agents (Cursor, Claude Code, Copilot)
install packages without a dry-run gate. Not yet validated with named users.

---

## Honest starting point (2026-11-28)

| Signal | Status |
|---|---|
| PyPI release | 2.0.0 published |
| Core check | Resolver dry-run (`uv`/`pip`) wired for `check-add` (Phase 0 landed locally) |
| GitHub stars | ~2 |
| PyPI downloads | ~100+/month (mostly self / CI) |
| Competing tools | `uv pip install --dry-run`, `pip install --dry-run --report` already resolve fully |

Marketing a shallow checker against those tools will not create lasting stars
or downloads. Fix the product first.

### What we are NOT building (this phase)

| Item | Why excluded | Bring back when |
|---|---|---|
| Custom transitive solver | `uv`/`pip` already solve this better | Never as a full reimplementation |
| Redis team baseline polish | No users asked; distracts from core | Named team wants shared baselines |
| VS Code extension polish | Distribution without a trusted core | Core resolve ships and agents stick |
| Private indexes | Credential design + niche demand | A user needs it for adoption |
| Fantasy TAM / enterprise savings copy | Damages trust on HN and Reddit | Never |

Older multi-version fantasy plans: [ROADMAP-ARCHIVE.md](ROADMAP-ARCHIVE.md),
[REAL-ROADMAP.md](REAL-ROADMAP.md). Those are not current status.

---

## Phase 0 — Make the promise true (Week 1)

**Outcome:** `pyconflict check-add` matches a real dry-run resolve. Never say
"safe" unless a full resolve says so.

**Severity:** Sev1 — false "safe" destroys trust for agents.
**Business value:** 10 — without this, launch is wasted.
**Priority:** P0

### Work

- [x] Prefer `uv pip install --dry-run` when `uv` is available
- [x] Fall back to `pip install --dry-run --report -` when `uv` is missing
- [x] Parse the plan: would install / would uninstall / resolution failed
- [x] Keep exit codes stable: `0` safe, `1` conflict, `2+` errors
- [x] Freeze a small JSON schema for agents (`status`, `package`, `plan`,
      `conflicts`, `suggestions`, `resolver`) — see `docs/check-add-response.schema.json`
- [x] Unit tests with recorded resolver fixtures (no network in unit tests)
- [x] One integration test against a real throwaway venv
- [x] Rewrite README: "wrapper around uv/pip resolve, not a new solver"
- [x] Remove or demote claims about accuracy that you have not measured

**Done when:** A conflict that `uv --dry-run` catches also fails
`pyconflict check-add`, and a safe add matches.

**Next after Phase 0:** Phase 1 (agent path). Do not start Phase 2–3 early.

---

## Phase 1 — One agent workflow that sticks (Week 2)

**Outcome:** An AI agent can check before install with one MCP tool and one
copy-paste rule. Demo takes under 30 seconds.

**Severity:** Sev2 — this is the adoption path.
**Business value:** 9 — agents are the sharp wedge.
**Priority:** P0 after Phase 0

### Work

- [x] MCP tool: `check_before_install` (name + optional version pin)
- [x] Cursor rule: never run `pip`/`uv` install until PyConflict returns safe
- [x] Claude Code skill or snippet with the same rule (`claude-integration/CLAUDE.md.snippet`)
- [x] Demo repo: broken env + prompt (`examples/agent-gate-demo/`)
- [x] 20-second terminal script (`examples/agent-gate-demo/run-demo.sh`; record locally for README GIF)

**Done when:** A stranger can follow README steps and reproduce the demo.

---

## Phase 2 — Soft validation (Week 3)

**Outcome:** Real people try it. You learn what confuses them. Fix within 24h.

**Severity:** Sev2
**Business value:** 8 — without quotes and friction data, public launch is guesswork.
**Priority:** P1

### Work

- [ ] Share with 10 people in Cursor / Claude Code communities
- [ ] Track: install success, first useful check, drop-off reason
- [ ] Collect 3 short quotes for the launch post
- [ ] Fix the top two friction bugs before public launch

**Done when:** At least 5 outsiders ran a real check, and the top friction is fixed.

---

## Phase 3 — Public launch (Week 4)

**Outcome:** One clear public story. Stars and first organic downloads.

**Severity:** Sev3
**Business value:** 7 — distribution after product is true.
**Priority:** P1

### Launch assets

- [ ] Show HN title: pain first — e.g. "Stop AI coding agents from breaking your Python env"
- [ ] First comment: before/after terminal output + one install command
- [ ] Post to r/Python and agent communities
- [ ] Submit to Python Weekly / similar lists if accepted
- [x] Pin an Issues template: "Did the check match uv/pip dry-run?" (`.github/ISSUE_TEMPLATE/resolver-mismatch.yml`)

**Success signals (honest, not vanity):**

| Window | Useful signal | Weak signal |
|---|---|---|
| Launch week | 50+ stars *and* outsiders filing issues / asking questions | Stars with zero issues |
| Month 1 | Repeat PyPI downloads outside your CI | One spike, then flat |
| Month 2 | Someone copies the Cursor rule or MCP into a real project | Only README clones |

---

## Phase 4 — Habit and retention (after launch)

Only start this after Phase 0–3 evidence.

- [ ] Optional CI snippet: gate PRs that change requirements
- [ ] Extras support if users ask (map to resolver extras)
- [ ] Private index design if a named user needs it
- [ ] Benchmark table: PyConflict vs raw `uv`/`pip` dry-run on N known cases
- [ ] Park VS Code / Redis work unless a user demand shows up

---

## Release gate (every version)

1. Changelog updated with facts only
2. Full CI green
3. Documented install path tested in a clean venv
4. Core check compared against `uv` or `pip` dry-run on fixture cases
5. Publish only from the intended tag / OIDC flow

A green CI run alone is not a release.

---

## Open decisions

| # | Question | Owner | Deadline |
|---|---|---|---|
| D1 | Require `uv` or keep pip-only fallback forever? | Tech | **Decided:** prefer `uv`, keep pip fallback |
| D2 | MCP lives in main package or stays `pyconflict-mcp`? | Tech | **Decided:** separate `pyconflict-mcp` (source / future PyPI) |
| D3 | Keep Python 3.8 if resolver wrapping needs newer tooling? | Tech | **Decided:** keep 3.8; resolver is subprocess-only |
| D4 | Public launch date after soft validation? | You | End of Phase 2 |

---

## What is next (do this now)

**Phase 3 is in flight** (public post shipped). Convert traffic: keep README / FAQ aligned
with resolver dry-run truth, answer issues within 24h, collect friction in
`docs/phase-2-validation.md` when outsiders actually try.

**Do not** expand into extras / private indexes / VS Code polish until launch feedback
asks for it.
