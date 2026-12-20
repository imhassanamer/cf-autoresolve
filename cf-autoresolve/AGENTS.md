# Agent Guide

## What
`cf-autoresolve` is a small async Python library that auto-resolves Cloudflare
Turnstile challenge pages over a CDP session.

## Where
- `src/cf_autoresolve/core.py` — all logic
- `tests/` — unit tests (no live network)
- `examples/nodriver_example.py` — runnable
- `docs/agent-guides/viral-launch-spec.md` — launch reference (load on demand)

## How (always apply)
- Use `uv` for all Python commands.
- Ruff for lint/format, mypy strict for types.
- Never hardcode live URLs, real credentials, or fabricated benchmark numbers.
- Never weaken the default safety checks: internal/loopback IP blocking, rate caps,
  dry-run modes.

## Progressive disclosure
- Build/lint/test: `.claude/skills/build-test-verify/SKILL.md`
- Commits & PRs: `.claude/skills/git-commit/SKILL.md`
- Launch rubric: `docs/agent-guides/viral-launch-spec.md`
