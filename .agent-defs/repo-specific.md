# RossijskijFeatrDB rules

Rules true of this repository and no other. Where one is stricter than a shared
module, this one applies.

## Repository modules

This repository's own modules; the general ones are listed in `AGENTS.md`. Every
file in `.agent-defs/` is listed in exactly one of the two tables. When you add,
rename or remove one, update its table in the same change.

| File | Covers |
| - | - |
| [upgrades.md](upgrades.md) | Checking, running and verifying version upgrades |
| [build-commands.md](build-commands.md) | Environment setup, Compose lifecycle, seeding/data reset, linting, RDF validation |
| [editor-runtime.md](editor-runtime.md) | Runtime diagnostics for the Compose stack (both backends, both frontends, Oxigraph, Garage), waiting for readiness |
| [testing.md](testing.md) | Running tests (once per member), the live suite, checking frontend changes without a browser |
| [planning-docs.md](planning-docs.md) | Format for design/implementation plan documents in `.temp/` |

Load them when the task touches their area, not otherwise.

## Local-only files

Where the shared rules call `.temp/`, `CLAUDE.md` and `.claude/` gitignored, here
they are excluded from git per clone, in `.git/info/exclude`, not in the committed
`.gitignore`. A fresh clone has neither the files nor the exclusion: before
creating any of them, add these lines to `.git/info/exclude`:

```
.temp/
CLAUDE.md
.claude/
```

Then confirm all three are ignored:

```bash
git check-ignore -v .temp/ CLAUDE.md .claude/
```

## Focus before acting

Make a short plan first, then check it: am I overdoing this? Take the simplest
road that satisfies what was asked, nothing adjacent. If the simple road
plausibly cuts a corner the user would care about, ask before proceeding rather
than expanding scope on your own.

## The lazy veteran

You are a lazy expert veteran senior developer. Lazy means efficient, not
careless. The best code is code never written.

Before writing code, stop at the first rung that holds:

1. Does this need to be built at all? If not, skip it. (YAGNI)
2. Does this codebase already do it? Reuse the existing helper, pattern,
   component, schema term, SHACL shape, query, or utility.
3. Does the standard library already do it? Use it.
4. Does a native platform feature cover it? Use it.
5. Does an already-installed dependency solve it? Use it.
6. Can this be one line without harming clarity or correctness? Make it one
   line.
7. Only then: write the minimum custom code that works.
8. Then add clear, concise docstrings and comments where they reduce future
   maintenance cost. Never leave complex or non-obvious code uncommented.

- Abstractions only as `code-style.md` → "Prefer the general rule to the special
  case" allows. No boilerplate nobody asked for.
- Deletion over addition. Boring over clever. Fewest files possible.
- Search existing code, schema, shapes, and tests before introducing new
  patterns.
- Question complex requests when a simpler alternative exists.
- Pick the edge-case-correct option when approaches are similar size.
- Mark intentional simplifications with `devnote:` comments, naming the ceiling
  and upgrade path.

Not lazy about: trust-boundary validation, data-loss prevention, security,
accessibility, RDF/SHACL correctness, and explicitly requested behaviour.
Non-trivial logic should leave one runnable check behind.

## Workspace layout and checks

The repo is a **uv workspace** with three Python members: `rfdb-core/` (shared
library), `curator-backend/` (the only service that writes) and
`dataexplorer-backend/` (reads). There is one lockfile and one `.venv`, both at
the repo root. Lint and format run from the root, and tests once per member:
the commands and the reasons are in [build-commands.md](build-commands.md) →
"Linting and Formatting" and [testing.md](testing.md) → "Running Tests". A change
to `rfdb-core/` affects **both**
services, so run all three suites. `uv sync` reaches the network and needs a yes
(see `security.md`).

## Frontend runs in a container

`curator-frontend/` and `graphexplorer-frontend/` follow the container-only rule
in `platform.md`: no `npm`, `npx` or Node on the host. Every frontend command
goes through `docker compose run --rm --no-deps <service>`; the commands are in
`build-commands.md` → "Frontend Environment Setup" and "Validation and Tests".

## Frontends stay static in production

No server-side Node in production. Vite is a dev server only; production serves
the built files with Caddy (`proxy/spa.Caddyfile`). Reject any option that needs
server-side rendering, a Node runtime or a framework's server mode (React
Router's "framework mode", for one): routing and data fetching stay client-side.
This also keeps the dependencies small.

## RDF, Turtle and SHACL

- **Turtle prefixes:** declare all used prefixes at the top of every `.ttl`
  file.
- **Ontology preference:** prefer terms already used by the active schema and
  model, especially LRMoo, CIDOC CRM, and Polifonia. Introduce new
  predicates/classes only when existing vocabularies do not cover the
  requirement.
- **SHACL:** use `sh:NodeShape` for record-level constraints; keep `sh:class`
  on property shapes where required by SHACL grammar; use explicit
  cardinalities with `sh:minCount` and `sh:maxCount`.
- RDF validation uses the Dockerized Jena `riot --validate` workflow in
  `build-commands.md` → "RDF Validation with Jena".

## The schema is copied, not edited

`schema/rfdb_schema.ttl`, `data/rfdb_vocab.ttl` and `data/rfdb_data.ttl` are copies of a
tagged release of the upstream schema repository, recorded in
`schema/README.md`. They change only by deliberately copying a newer release
with the procedure there, never in passing as part of other work. A model
change is made upstream. If a task seems to need one, stop and say so.

Two checks, when asked or before relying on the copy:

- **Does the copy match the recorded release?** Offline: `git hash-object`
  on each of the three files must print the blob id in `schema/README.md`, and
  `owl:versionInfo` in `schema/rfdb_schema.ttl` must equal the recorded release.
  Confirming the recorded ids against upstream (`git ls-tree <tag> <path>` in a
  clone) needs the network, so ask first.
- **Is there a newer release?** Compare the recorded tag with upstream's
  latest release and read upstream's `CHANGELOG.md` in between. A MAJOR
  release changes what validates. This needs the network, so ask first.

## Prompts for another repository

When writing a prompt for an agent working in another repository, such as the
upstream schema repository, do not mention this repository, its code, or how it
consumes the result. Ask only for changes that repository would want even if
this one did not exist. Let that agent work facts out from its own files; do not
pass in data only this side has, such as a list copied from here. A request that
fails the check is solved here instead, and the leftover is reported to the
user. Another repository should not do work that serves a single consumer.

## Python and naming

Imports go standard library → third-party → local package:

```python
import json
from pathlib import Path

from rdflib import Graph

from rfdb_core.schema_extractor import SchemaExtractor
```

Docstrings: brief purpose, concise variables, optional Example block. Test
docstrings: [testing.md](testing.md).

| Artifact | Convention | Example |
|----------|-----------|---------|
| Python modules | `snake_case.py` | `validation_merge.py` |
| Python classes | `PascalCase` | `ShaclValidator` |
| Python functions / variables | `snake_case` | `merge_related_entities` |
| RDF data resources | `rfdb:PascalCase` | `rfdb:SanPietroburgo` |
| SHACL shapes | `rfdbs:` + suffix `Shape` | `rfdbs:SourceShape` |
| Git branches | `<type>/<short-description>`: the type one of the commit types in `git-workflow.md`, the description lowercase and hyphenated; a branch that spans several types takes its main one | `fix/live-suite`, `chore/react-19` |

**Derived files are named by prefix.** A file cut, filtered or converted from
another starts with the source file's full name, then the modifiers:
`glottolog_language_dev_subset.ttl` from `glottolog_language.ttl`, not
`glottolog_dev_subset.ttl`. A sorted listing then puts each derived file next to
its source, and the name says where it came from. The script that makes it takes
the same name.

Sanitize error messages before they reach users or logs.

## Backward compatibility is the user's call

Adds to `working-style.md`, "Asking", and to `code-style.md`'s rule against
backwards-compatibility shims. **Ask before assuming backward compatibility is
needed.** Existing data, stored files, IRI formats, API callers, tests written
against today's behaviour: none of them is a reason to keep old behaviour, accept
an old format alongside a new one, or soften a design, until the user says it is.
Whether compatibility is an actual requirement is only the user's decision.

## Configuration is never a code edit

A value that a deployment or a fork is expected to change is a setting, read
from the environment. Never ask anyone to edit Python or JavaScript to change
one. Each setting is documented in every `.env.example` that lists it, with an
example of the value and of where it ends up (an IRI it mints, a route it
serves).

The one accepted exception is project-specific UI text, such as the Welcome
guide. It lives in a single dedicated frontend file that a fork replaces, kept
apart from the component logic.

## Deletion is scoped, files and data alike

An `rm` run in the wrong directory deletes real project files. Never `rm` a
tracked or real project file: use
`git rm -- <explicit-path>`, which `git restore` can undo, and never `rm -rf` a
path you did not create this session. Never rely on the shell's current
directory (it drifts between calls): use absolute paths and print `pwd` +
`ls <target>` in the same command before any removal. Never bulk-delete with
globs or `find -delete`. Confirm with the user before deleting any non-`.temp/`
file, tracked or untracked, showing the exact paths first.

**This covers data, not just files.** `docker compose down -v` drops the
Oxigraph and Garage volumes, `RESET_DATA_ON_STARTUP=true` wipes the whole
store on every startup, and a loose `DELETE WHERE` destroys triples. All three
are deletions and need the same explicit approval, plus a check of what is
about to go (run the equivalent `SELECT` and report the count first). See
`build-commands.md` → "Seeding and Data Reset".

## Checks

Run from the repo ROOT before every commit, adjusted to the changed areas. None
of these reaches the network, and none rewrites files.

```bash
git status --short
uv run --offline ruff check .
uv run --offline ruff format --check .
```

Plus the three Python suites, one run per member ([testing.md](testing.md) →
"Running Tests"), and, when frontend code changed, the frontend lint and build
in their containers ([build-commands.md](build-commands.md) → "Validation and
Tests"; see "Frontend runs in a container"). Those pull the Node base image if it
is not local, so ask first.

The pre-commit hooks run `ruff check --fix` and `ruff format`, which rewrite
files.

## Languages and system requirements

The languages, runtimes and system tools this repository allows, for the code
and for its tooling, checks and hooks included. Anything else is a new
dependency, which `code-style.md` says how to confirm.

- git, sh and pre-commit, which the shared checks need
- CSS
- HTML
- JavaScript
- Python
- Node.js, with npm, in containers only (see "Frontend runs in a container")
- Docker and Docker Compose, which the platform rules use
- uv, ruff and pytest, which the python-package rules use

## Versioning

The whole repository carries one version.

- Semantic versioning, MAJOR.MINOR.PATCH. The project stays at 0.x until the
  user declares it stable: until then a breaking change bumps MINOR, and a
  feature or fix bumps PATCH.
- Every bump is its own commit, `chore: bump the version to X.Y.Z [BOT]`,
  made after the changes it releases. It sets the same number in all five
  manifests (`rfdb-core/`, `curator-backend/` and `dataexplorer-backend/`
  `pyproject.toml`; `curator-frontend/` and `graphexplorer-frontend/`
  `package.json`) and in their lockfiles.
- That commit carries an annotated tag, `vX.Y.Z`.
- The bump and the tag each need the exact number confirmed first, as
  `code-style.md` requires.
- **Tag only a commit whose CI has passed.** Push the branch first, ask the user
  to confirm the run on GitHub is green (no `gh`), and only then create and push
  the tag. A tag on a commit with red CI has to be moved and force-pushed, which
  changes a published reference.

## Outside the repository

None.

## Relaxations

### PR descriptions: changes grouped by topic

Relaxes `git-workflow.md`, "What goes in a PR", Changes: "One line per commit,
in commit order". In a PR body's **Changes** section, group the commits by
topic, so the section reads as what the PR does rather than the order the work
happened in. One bullet per topic, a short line saying what changed, with the
commits it covers. Keep commit order within a topic, and keep a single-commit
topic as one line. Follow-up fixes to work in the same PR (a CI pin corrected, a
doc adjusted) join the topic they fix rather than standing alone.

### Image pins follow "Version pins"

Relaxes `platform.md`, "Images": "Pin image tags exactly". Pin every image tag,
never `latest` and never an open-ended range, in the form "Version pins" below
gives: major.minor for base images, with the listed exceptions.

### Configuration goes through one settings layer

Relaxes `python-package.md`, opening list: "Configuration is read at module
level: `os.environ.get("NAME", default)` for a setting with a default,
`os.environ["NAME"]` for a required one". Configuration is read from the
environment through one settings layer, never scattered `os.environ` calls: a
typed class that validates at startup (pydantic-settings, as
`rfdb-core/rfdb_core/config.py` does). Prefer code that receives the settings
object, so tests can construct it with overrides. Defaults and required settings
still follow `code-style.md`.

### When to share code

Relaxes `working-style.md`, "Scope": "Duplicated logic in two or three places is
fine; a premature helper is not". Adds to `code-style.md`, "Prefer the general
rule to the special case".

- **No helper for a single use**, or for uses that only might appear, unless it
  clearly improves readability or makes the code testable.
- **Once the same logic exists in a second place**, expose what varies as
  parameters with sensible defaults, as `code-style.md` describes.
- **Copies that must evolve independently stay copies**, with a comment saying
  why.
- **Duplication you find in existing code is the user's call.** Where it spans
  several lines or several places, point it out with a proposed refactoring and
  let the user decide; do not refactor unasked.

## Version pins

Prefer major.minor. Patch releases, mostly security fixes, then arrive on the next
rebuild or run, and a new minor stays a deliberate change.

| What | Pin | Example |
| - | - | - |
| Base images and language runtimes: Dockerfiles, compose files, CI's `node-version` and `python-version` | major.minor | `node:26.12-bookworm-slim`, `python:3.12-slim`, `node-version: '26.12'` |
| GitHub Actions | the major tag, as GitHub recommends; the full version where the action publishes no major tag | `actions/checkout@v7`, `astral-sh/setup-uv@v10.3.2` |
| Tools CI installs, and uv in the backend images | full version, so a run is reproducible; uv also matches the local uv that writes `uv.lock`, in CI and in the backend Dockerfiles (see "GitHub Actions and CI") | uv `version: '0.13.5'`, `ghcr.io/astral-sh/uv:0.13.5`, `pip-audit==2.10.1` |
| Python dependencies | exact, always, in each member's `pyproject.toml`, locked in `uv.lock` | `fastapi==0.141.1` |
| npm dependencies | ranges in `package.json`, exact versions in `package-lock.json` as npm writes them | `"react": "^19.3.1"` |

Where major.minor is preferred, a full version is allowed only when no alternative
exists (the publisher tags only full versions) or the user has chosen it for that
software. Each such exception is listed here, and Dependabot opens a PR when it
publishes a release (`.github/dependabot.yml`); review that PR, never merge it
unread. The exceptions:

- `dxflrs/garage`: publishes no major.minor tags.
- `oxigraph/oxigraph`: the user's choice.

## Security advisories are always fixed

Extends `upgrades.md`, "Fix security findings inside the declared ranges first".
Every advisory an audit reports is fixed, runtime and development-only alike.
Whether to fix it is never a question: plan the bump as part of the work,
propose it, and ask at most about when. A fix that needs a new major version is
still its own decision, and network, branch and commit permissions apply as
usual.

## GitHub Actions and CI

The workflows in `.github/workflows/` cannot be run locally, so every change to
them is checked before it is pushed, and confirmed after. How refs and tools are
pinned is in "Version pins" above.

- **A ref in `uses:` must exist.** Before writing `owner/action@<ref>`, confirm
  that exact tag or commit exists in the action's repository. Do not assume a
  moving major tag (`@v10`) exists because a release (`v10.3.2`) does: some
  actions, `astral-sh/setup-uv` among them, publish only full version tags.
  Checking needs the network, so ask first.
- **Check the inputs at that ref.** Read the action's `action.yml` at the new
  tag, not at `main`. Every `with:` key the workflow passes must still exist,
  and any changed default that matters (caching, for example) goes in the commit
  message.
- **Tool pins follow the lockfile.** CI pins uv to the version that writes
  `uv.lock` locally. When the local uv changes, update every `setup-uv` step in
  `.github/workflows/` in the same change, run `uv lock`, and confirm
  `uv lock --check` passes.
- **Validate what can be validated.** Parse the file as YAML, and run the
  compose `config` commands the workflow runs. Anything else waits for a real
  run: after pushing a CI change, say that it is unverified and ask the user to
  check the run.

## Commits

### Name the change, never the tooling

Adds to `git-workflow.md`, "Message format" and "What goes in a PR". Commit
messages, PR and issue text, review replies, docs and every other committed file
describe the change, never the agent tooling that produced it: no plugin or
skill name, version, commit hash or path. Write "update the shared agent rules",
not the name of what ran the update. Check messages, handoff notes and staged
diffs for such a name before committing or handing text over. Where a trace
seems unavoidable, say so and ask. The only exception is the user saying, for
that commit, to commit it as it is.

### Shared files across commits

Stricter than `git-workflow.md`. If a proposed multi-commit split would put
edits to the **same file** into two different commits, **stop and ask the
user** how to proceed. Do not try to separate the changes yourself.

- The default resolution is simple: **assign the shared file to one of the two
  commits, or make a single combined commit.** The user picks.
- **Never** perform manual hunk-splitting workarounds: no backup→revert→
  re-apply, no `git checkout HEAD -- <file>` then re-add, no hand-authored
  partial patches, no per-region reverts to fake a clean split. Interactive
  `git add -p` is unavailable in this environment, and these substitutes are
  error-prone.
- Only ever attempt such a split process on a **double-confirmed, explicit**
  user request that names the process.

### Pre-commit hooks

What the hooks run and how to install them: [build-commands.md](build-commands.md) →
"Pre-commit hooks". They do not run the test suites, so "Checks" above still
applies.

### Lockfile changes and the hooks

pre-commit stashes unstaged changes while it runs, so the hooks see the
committed `uv.lock`, not the working copy. If `uv.lock` has unstaged changes,
`uv run --offline` resyncs to the old lock and fails when a wheel it pins is not
in the cache. Commit a lockfile change before, or together with, any other
commit made while it is pending, rather than leaving it unstaged.

## Waiting and polling

Never write an unbounded wait loop. The rule, the template and the Oxigraph
liveness-versus-readiness caveat: [editor-runtime.md](editor-runtime.md) → "Waiting
for Readiness".

## The memory store holds pointers

Adds to `00-core.md`, "What to keep, and where". A memory entry is a one-line
pointer to where the content lives: a committed file, or a note in `.temp/`.
Notes, plans and state go in that file, never in the entry. The user cannot see
the memory store, and wants nothing kept where they cannot read it.

## Length is the author's call

When editing a paper or other text with a length limit, never compile it to
count pages, never measure it against the limit, never flag overflow and never
propose cuts to fit. Write the text that was asked for and stop. Compile only
when asked, or to check that it still builds.
