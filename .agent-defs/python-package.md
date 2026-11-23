# Python package conventions

`code-style.md` holds the general conventions, including type hints, private
helpers, configuration and dependencies. In Python:

- Type hints use `X | None` unions, not `Optional[X]`.
- `logging.getLogger(__name__)` per module. No `print()` in package code; CLI
  progress output is the exception.
- Configuration is read at module level: `os.environ.get("NAME", default)` for
  a setting with a default, `os.environ["NAME"]` for a required one.
- Module docstrings explain why the module exists.
- Blocking CPU work called from an `async def` route goes through a thread pool,
  never inline.
- The package manager is uv add / uv lock: `pyproject.toml` and the lockfile are
  edited through it.

## Checks

Run the commands under Checks in `repo-specific.md`, and still reason about
correctness explicitly rather than treating green as proof. Say plainly when a
change is unverified.

When writing them for a uv project, run each tool with `uv run --offline`: it
stops a moved lockfile from turning a test run into a download. If one fails
for a missing package, ask before syncing. In a uv workspace, where the root
`pyproject.toml` has a `[tool.uv.workspace]` table, run the tests per member,
`uv run --offline --directory <member> pytest -q`: pytest run from the root
collects every member under one rootdir, and two members shipping the same
top-level package name shadow each other.

## Version bumps

A bump here touches `pyproject.toml`, any deployment manifest and the lockfile,
which is why `code-style.md` asks for the exact number before any of them.
