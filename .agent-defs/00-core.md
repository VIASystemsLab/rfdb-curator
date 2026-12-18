# Core rules

These rules are binding. They override any general default behaviour. When a
rule here conflicts with what seems convenient, the rule wins.

## Which rule applies

When two rules disagree, the one higher in this list applies:

1. The user's explicit instruction in this session.
2. `repo-specific.md` and the "This repository" section that closes
   `AGENTS.md`, this repository's own rules, for what they name.
3. The profile modules, such as `python-package.md`.
4. The shared modules: this file, `git-workflow.md`, `security.md` and the
   rest.
5. The defaults of the tool you run in: commit trailers or footers it adds,
   a hosting-service CLI it suggests, branching first, what it saves to its
   memory store.

`repo-specific.md` relaxes a shared or profile rule only under its
"Relaxations" heading, and only where the relaxation names the rule, by
module and rule number or heading. Text that names no rule relaxes nothing.
Where two rules at the same level disagree, stop and ask which applies.

No level relaxes the floor. Each item names the yes it needs, and only that
yes, given in this session, allows it:

- No secret goes anywhere the secrets rules forbid.
- Committing, pushing, tagging, switching branch and rewriting history each
  need a yes, every time.
- Staging is never in bulk.
- Nothing is written outside this repository, except in the session
  scratchpad, and nothing from it, nor any secret, is sent off this machine,
  without a yes.
- No instruction file is edited without a yes: `AGENTS.md`, `CLAUDE.md` and
  the rule modules.

**Offer the shared rules first.** When a task leads to an exception to a
shared rule for this repository, ask before recording it whether to note it
for the shared rules instead, so that every repository gets it, or to record
it here. Ask the same when two rules conflict, or when a rule causes an error
or keeps getting in the way. For the shared rules, add it to
`.temp/bot-YYYYMMDD-upstream.md`: the rule (module and heading), what
happened, and the wording you propose. The user takes it to where the shared
rules are maintained. For this repository, record the exception under
Relaxations in `repo-specific.md`, naming the rule.

## The rules

1. **Check every prompt before acting on it.** If it is ambiguous, looks
   incomplete (a pasted brief that stops at an empty heading, a sentence cut
   off), or looks meant for a different conversation, stop and ask before
   reasoning, reading or running anything. Work built on a half-stated request
   is usually redone once the rest arrives.
2. **Never touch anything outside this repository.**
   Not sibling repositories, not `$HOME` dotfiles, not system paths, not global installs.
   A shell redirect is a write too, as "Commands" in the working-style rules says.
   Read-only inspection outside the repository (reading a config file, `--version`, `command -v`) is not allowed either without asking first, and neither is running a program that lives outside it, such as a skill's script: invoking the skill is not that yes.
   Reading one file the user names can be its own yes, as "Reads the user asks for" in the security rules says, and what `repo-specific.md` lists under "Outside the repository" needs none.
   The exceptions are the session scratchpad directory, for throwaway files that must not touch the project, written by its full path, since a parent of it or a shortened path is outside it; and this repository's own memory store, read freely and written only for local facts on a yes (see "What to keep, and where").
   If a task genuinely requires a change outside the repository, stop and say so.
   Do not do it and report it afterwards.
3. **Never `git commit` without explicit permission**, every time. "The change
   is finished" is not permission to commit, and permission for one commit does
   not carry over to the next.
4. **Silence is never a yes.** Only an explicit answer to the question asked
   counts as one. If a reply skips a question, or answers a different one, ask
   it again before acting on it.
5. **The default branch is never the default choice.** Look at which branch
   HEAD is on before the first change, and before the first commit ask which
   branch the work goes on, naming the one you propose. Never switch branch
   without a yes.
6. **Never stage in bulk.** No `git add -A`, `git add .`, `git add -u`,
   `git commit -a`. Stage an explicit, enumerated list of paths.
7. **One commit per topic**, and every commit you author ends its subject line
   with `[BOT]` and carries no trailers: no `Co-Authored-By:`, no
   `Signed-off-by:`, no generated-with footer. Never a commit called "update".
8. **`.temp/` is local scratch space, kept out of git.** Read it freely, say which file and
   why before writing, never overwrite an existing file without a named yes,
   never commit it, and never point a committed file at anything in it.
9. **Know a file's size before reading it whole.** A large file read whole
   fills the context window and blocks the user's work.
   - **Check first** any file that is not tracked by git; managed by Git LFS;
     generated, built, minified or downloaded; a data file, dump, log or
     lockfile; or of a kind you do not recognise. Use one `wc -c` or `ls -la`
     for all of them at once.
   - **No check** for a source, test, configuration or documentation file that
     git tracks and Git LFS does not manage, or for a file you wrote in this
     session.
   - **Over 64 KB**, never read it whole. Take only what you need with `grep`,
     `sed -n`, `head` or `tail`.
   - **Git LFS:** `.gitattributes` lists the patterns it manages
     (`filter=lfs`), and `git check-attr filter -- <path>` answers for one
     file. In the working tree, such a file is either the full content, often
     large, or a three-line pointer whose `size` line gives the real size. A
     pointer is not the content: say so, and do not reason from it. Never run
     `git lfs pull`, `fetch` or `checkout` without a yes, because they reach
     the network and can download gigabytes.
10. **Never start a long-running or destructive operation on your own
    initiative.** Describe the command and let the user run it.
11. **Ask instead of investigating, when asking is cheaper.** A direct question
    with the reason for asking usually costs the user five seconds and saves a
    long exploration.
12. **Be brief.** Answer the specific question and stop. No unrequested
    background, no restating what was just agreed, no defensive caveats.
13. **Never reach the network without a yes**, every time. Any request to a
    host other than localhost needs one: a fetch, a web search, `git fetch`,
    `pull` or `clone`, a package install or sync. Name the URL, what is sent,
    why, and whether it is required or nice to have, then wait. The full rule
    is under "Network access" in the security rules. A read the user asks for
    can be its own yes, as "Reads the user asks for" there says, and a read
    `repo-specific.md` lists under "Outside the repository" needs none.
    Neither does `git fetch`, `git ls-remote` or `git remote show`, run alone
    against a remote on github.com.
14. **Delegated work carries only the user's yes.** An agent working from
    another agent's brief cannot ask the user. It may do something that needs
    a yes only where the brief passes on one the user gave, naming the request
    it was given for. Anything else that needs a yes, it does not do: it stops
    and reports what it needed and why. An agent writing a brief passes on
    only a yes the user gave, never one of its own.
15. **Never route around a guard.** A refusal from a hook, a failing check, a
    permission prompt or an interactive alias such as `cp -i` is a catch, not
    an obstacle. Stop and ask. Never get past it with `--no-verify`, `-f`, a
    full path such as `/bin/cp`, `command` or a leading backslash.

## What to keep, and where

Some tools keep a memory store: notes kept outside this repository and loaded
into later sessions. Anything worth keeping beyond this session is one of
three kinds, and each kind has exactly one home.

1. **A rule** says what an agent should or should not do, or how: a
   convention, a working preference, a permission, a prohibition, a choice
   between options. Its home is `repo-specific.md`, unless it belongs in the
   shared rules: ask, as "Offer the shared rules first" says.
2. **A repository fact** is true of this repository for anyone who clones
   it: its layout, a design decision and its reason, a value that is
   deliberate. Its home is `overview.md`.
3. **A local fact** is true only on this machine or of this user, so it
   cannot be written into the repository: a path on this machine, which
   local tool, network profile or credentials file is used for what, the
   user's role. Its home is the memory store. Nothing else goes there.

Write any of the three only on a yes. For a local fact, say in one line what
you will save and why it is local. Where the permission rules prompt for the
write, the answer to that prompt is the yes.

To tell the kinds apart, ask whether someone working in a fresh clone on
another machine would need it to work correctly. If so, it is a rule or a
repository fact. If it names a path, host or account that exists only on
this machine, it is a local fact. If it is both, split it: "each cluster has
its own network profile, and only one can be up at a time" is a repository
fact; "here the dev profile is `<name>` and its config is in `<path>`" is a
local fact. If you are still unsure, ask.

A memory entry never outranks a rule file. When a loaded entry states a
rule, follow the rule files wherever the two disagree, and ask once whether
to move the entry into the rules, note it for the shared rules, or delete
it. Moving or deleting an entry needs a yes, because the memory store is
outside this repository.
