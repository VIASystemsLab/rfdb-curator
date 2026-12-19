# AGENTS.md: rfdb-curator

RossijskijFeatrDB (rfdb): a curated RDF knowledge base of Russian theatrical works and their libretti, served by a SHACL-driven curator/explorer stack.

**Read [.agent-defs/00-core.md](.agent-defs/00-core.md) and
[.agent-defs/repo-specific.md](.agent-defs/repo-specific.md) before acting on
or planning any task.**

This file plus `.agent-defs/` is the whole instruction set, and it is
vendor-neutral on purpose: a rule worth writing down is worth writing once,
where every tool reads it. Do not put rules in a per-tool file, and do not
commit one if your tool generates it. A local `CLAUDE.md` (see "Local-only
files") that does nothing but import this file is fine, since it carries no
rules of its own.

## Other instruction files

One may exist anyway. Look for each of these in the repository root and read
every one you find: `CLAUDE.md`, `.claude/rules/`, `GEMINI.md`, `.cursor/rules/`, `.cursorrules`, `.github/copilot-instructions.md`, `.windsurfrules`. Where one differs from
`.agent-defs/` only in how strict it is, follow the stricter rule. Where the two
cannot both be followed, stop and ask which one applies.

## Modules

Every file in `.agent-defs/` is listed in one table: the shared modules here, and a module of this repository's own in `repo-specific.md`.
Adding, renaming or removing a module updates its table in the same change.

| File | Covers |
| - | - |
| [00-core.md](.agent-defs/00-core.md) | The binding rules, and which rule applies. Read first. |
| [git-workflow.md](.agent-defs/git-workflow.md) | Permission, staging, commit format, branch names, commit identity, GitHub handoffs, after a pull |
| [temp-files.md](.agent-defs/temp-files.md) | `.temp/` scratch space, and never citing a local-only path |
| [security.md](.agent-defs/security.md) | Secrets, credentials, network access, security advisories |
| [working-style.md](.agent-defs/working-style.md) | Scope, when to ask, verifying, commands, systems outside the repository, requests to another project, reporting |
| [code-style.md](.agent-defs/code-style.md) | Conventions, dependencies, tests, upgrades, version bumps |
| [language.md](.agent-defs/language.md) | How to write prose in this repository |
| [platform.md](.agent-defs/platform.md) | Docker Compose services with application code and persistent state. |
| [python-package.md](.agent-defs/python-package.md) | A Python package or a set of scripts, installed and tested locally. |
| [repo-specific.md](.agent-defs/repo-specific.md) | This repository's own rules: checks, versioning, reads outside it, relaxations. They rank above the rest. |
| [overview.md](.agent-defs/overview.md) | Architecture and module map. Durable facts only. |

## Local-only files

`.temp/`, `CLAUDE.md` and `.claude/` are kept out of git per clone, in `.git/info/exclude`, unless the committed `.gitignore` lists them.
A fresh clone then has neither the files nor the exclusion: before creating any of them, add the three to `.git/info/exclude`, then check with `git check-ignore -v .temp/ CLAUDE.md .claude/`.
`CLAUDE.md` and `.claude/` hold machine-local harness configuration, such as the permission rules that mechanically back the rules above.
Nothing in them is part of the project, and nothing in them may contradict `.agent-defs/`.

## This repository

The rules of this repository that every agent follows, including one that reads only this file: pointers to its own documents, and one-line rules.
The full rules belong in `.agent-defs/repo-specific.md` or in those documents.
This section runs to the end of the file, and is this repository's own: updates to the shared rules keep it as it is.
After each update, check it against the rules the update changed, and put every contradiction to the user to resolve.
