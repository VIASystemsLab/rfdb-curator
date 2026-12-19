# Python package conventions

`code-style.md` holds the general conventions, including type hints, private
helpers, configuration and dependencies. In Python:

- `logging.getLogger(__name__)` per module. No `print()` in package code; CLI
  progress output is the exception.
- Configuration is read from the environment through one settings layer, never scattered `os.environ` calls: a typed class that validates at startup, pydantic-settings where pydantic is already a dependency, otherwise a frozen dataclass filled in one module.
  Code receives the settings object, so tests can build one with overrides.
- Blocking CPU work called from an `async def` route goes through a thread pool,
  never inline.
- The package manager is uv add / uv lock: `pyproject.toml` and the lockfile are
  edited through it.

## Checks

Run the commands under Checks in `repo-specific.md`, and still reason about
correctness explicitly rather than treating green as proof. Say plainly when a
change is unverified.

When writing them for a uv project, run each tool with
`uv run --offline --no-sync`. `--offline` stops a moved lockfile from turning a
test run into a download. `--no-sync` stops uv from deleting and recreating
`.venv` when it judges it out of date, which `--offline` alone does not
prevent. If one fails for a missing package or a stale environment, ask before
running `uv sync`. In a uv workspace, where the root
`pyproject.toml` has a `[tool.uv.workspace]` table, run the tests per member,
`uv run --offline --no-sync --directory <member> pytest -q`: pytest run from the root
collects every member under one rootdir, and two members shipping the same
top-level package name shadow each other.

## Version bumps

A bump here touches `pyproject.toml`, any deployment manifest and the lockfile,
which is why `code-style.md` asks for the exact number before any of them.
