# Secrets and network access

## Secrets

- `.env` and friends are gitignored and stay that way. `.env.example` holds
  placeholder keys only, never real values.
- Never echo, log, or paste a secret value into a commit message, a document, a
  scratch file, a memory store, or chat.
- A value that has ever been committed is compromised forever, whatever the
  current tree looks like. Never reproduce one anywhere, including in a
  deployment secret.
- Deployment secrets are created imperatively on the platform, never written to
  a file in this workspace, not even a gitignored one, because workspace files
  are read by editor extensions and agents.
- Never run any credential command: `docker login`, `aws configure`,
  `npm login`, `gh auth login`, `oc login`, `vercel login`, `netlify login`.
  Deployment against the real host is the user's to run, or CI's.
- Double-check file contents, not just filenames, before staging anything that
  looks credential-shaped.

## Network access

Reaching any host other than localhost is the user's call. Ask first, every
time, and wait for a yes. A yes covers the requests it was given for, not the
next ones. A read the user asks for can be its own yes: see "Reads the user
asks for". Reading what `repo-specific.md` lists under "Outside the
repository" needs none, and neither does a read-only git command to github.com,
as below.

Each request states:

- the exact URL or host, and what will be sent to it;
- why it is needed;
- whether it is required or nice to have. Required means the task cannot be
  finished without it. Nice to have means the task is done and the request
  would only add a check or a detail. Say what is lost if the user declines.

When a task needs several requests, such as a run of web searches, list them
together and ask once. The yes covers that list and nothing added to it later.

This covers every way of reaching the network:

- `curl`, `wget`, `ssh`, `scp`, `rsync`, `nc`;
- HTTP from code: `requests`, `urllib`, `pandas.read_csv` on a URL, any script
  that downloads;
- web fetch and web search tools, and any MCP tool backed by a remote service;
- `git fetch`, `git pull`, `git clone`, `git ls-remote`, `git remote show`,
  `git push`, `gh`;
- package installs and syncs: `uv sync`, `uv add`, `uv lock`, `uv pip`, `uvx`,
  `pip install`, `npm install`, `npm ci`, `npx`, `pnpm`, `yarn`;
- image pulls: `docker pull`, and `docker compose pull`, `build` or `up` when an
  image is not already local.

It applies even when nothing private is sent, such as looking up a public
exchange rate: do the work offline, then propose the lookup.

One exception needs no yes: `git fetch`, `git ls-remote` and `git remote show`
against a remote on github.com.
They change nothing on github.com, and in the clone only what a fetch records, never a local branch or the working tree.
It covers each run alone, with read-only options, never chained with another
command, and never a refspec that writes a local branch.
In a repository with submodules it covers a fetch only with
`--no-recurse-submodules`, since the submodules' remotes may live anywhere.

Use a tool's offline mode where it has one. Plain `uv run` syncs the
environment, and downloads, whenever the lockfile has moved. `uv run --offline`
does not download, but still syncs, which `--no-sync` stops.

Where this clone has the permission rules (`.claude/settings.json`, written
per clone), they prompt for or block the common commands above, but they cannot
see a URL opened from inside a script. The rule holds either way.
They leave out the three git commands of the exception, since they cannot see
where a remote points: ask for those all the same when it is not on github.com.

## Reads the user asks for

A read the user asks for is its own yes only when all of the conditions for its
kind hold.

**Over the network:**

1. It is one command, and it contacts only the host or system the user named.
2. It only reads. It changes nothing, remote or local: no file, cache,
   lockfile, session or login state.
3. It uses no credential, stored or not: no login, token, key or network
   profile.
4. It sends nothing the user did not name.

**A file outside this repository:**

1. It is one file, and the user named it, by path or so that only one file
   fits.
2. It is only read: never run, sourced or changed.
3. It holds no credential. Kubeconfigs, `.netrc`, cloud credential files, SSH
   keys and `.env` files usually do.
4. Rule 9 of the core rules still applies: check its size first.

Show the exact command in the same message, then run it. If any condition
fails, or you are not sure it holds, ask as for any other request. Name what
the user may not know: every other request or file it needs, what it sends,
what it changes, and which credential it uses. Running a program outside this
repository, even with `--version`, is not covered by this section, and still
needs a yes.

## Security advisories

Every advisory an audit reports is fixed, runtime and development-only alike.
Whether to fix it is never a question: plan the upgrade as part of the work, as "Upgrades" in `code-style.md` says, propose it, and ask at most about when.
A fix that needs a new major version is still its own decision, and the network, branch and commit permissions apply as usual.
