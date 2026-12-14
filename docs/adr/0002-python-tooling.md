# ADR-0002: Python tooling

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

The service is written in Python and is meant to meet production standards,
since it serves as a portfolio project that reviewers will judge on code quality.

- Python does not enforce type hints at runtime, so type errors surface late
  unless a static checker is part of the workflow.
- The project has a single maintainer: tooling must be low-maintenance and few in number.
- Development happens under WSL; CI runs on GitHub Actions. Local checks and CI
  must run the same tools in the same versions.

## Decision

| Tool | Purpose | Configuration choices |
|------|---------|-----------------------|
| uv | Python versions, dependencies, lockfile, task runner | Python 3.14; `uv.lock` committed |
| ruff | Linting and formatting | Curated rule set (E, W, F, I, B, UP, SIM, C4, RUF, ASYNC, PT, FAST) instead of `ALL`; line length 120 |
| mypy | Static type checking | `strict = true`, Pydantic plugin, checks `src` and `tests` |
| pytest | Testing | `--import-mode=importlib`, `strict = true` |
| pre-commit | Fast local feedback before commit | Local hooks via `uv run --locked`; standard hygiene hooks (whitespace, large files, TOML/YAML) |

## Alternatives rejected

- **pip + venv / Poetry instead of uv:** uv covers Python installation, dependency
  management and command execution in one tool and is considerably faster.
- **black + flake8 + isort instead of ruff:** ruff replaces all three with one tool
  and one configuration, and adds rules such as pyupgrade and async checks.
- **Pyright / ty instead of mypy:** both are viable; mypy is chosen for maturity and
  because the official Pydantic plugin is mypy-specific.
- **mirrors-mypy / ruff-pre-commit hooks:** they install tools in isolated environments
  with separately pinned versions; local hooks keep `uv.lock` as the single source.

## Consequences

- `uv.lock` is the single source of truth for tool versions; hooks and CI run identical commands.
- CI is the authoritative gate; pre-commit hooks are a convenience and can be bypassed.
- Strict typing adds friction with untyped third-party libraries (stubs or per-module ignores needed).
- Contributors need `uv` on their PATH and must run `pre-commit install` once.
- uv and ruff come from the same vendor (Astral), which concentrates tooling risk.

## Revisit when

- ty (or another checker) is stable and the Pydantic integration no longer requires mypy.
- The ruff rule set produces recurring noise that is suppressed rather than fixed.
