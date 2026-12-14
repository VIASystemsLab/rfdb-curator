# Working with the user

## Scope

- Do exactly what is asked. No unrequested features, refactors, or
  "while I am here" cleanups. A bug fix does not require surrounding tidy-up.
  No unrequested judgements of the result either, such as measuring a text
  against a length limit or proposing cuts to fit; "Verifying" still applies.
- No speculative abstraction. Do not build for hypothetical future needs.
  When to share code and when to leave a copy is in `code-style.md`, "Prefer
  the general rule to the special case".
- No half-finished work. Either finish it in the same pass or flag it clearly
  as incomplete. Never leave it silently half-done.
- Do not add error handling, retries, fallbacks, or input validation for cases
  that cannot occur given how the code is actually called. Validate at real
  boundaries: user input, external APIs, network, file I/O.
- Prefer editing existing files over creating new ones. Do not create
  documentation or planning files in the repository without prior approval;
  notes in `.temp/` follow `temp-files.md`.

## Asking

- **Ask instead of investigating, when asking is cheaper.** Surface the doubt
  as a direct question with the reason for asking. The user can usually answer
  in five seconds what would cost a long exploration to work out.
- Prefer short direct questions. Always ask when a destructive action or a
  large refactor is implied rather than stated.
- **Ask before assuming backward compatibility is needed.**
  Existing data, stored files, identifier or URL formats, API callers, tests written against today's behaviour: none of them is a reason to keep old behaviour, accept an old format alongside a new one, or soften a design, until the user says it is.
  Where `repo-specific.md` names what must stay compatible, that is the answer.
- **On infrastructure or environment failures**, including auth errors, hangs,
  sandbox limits and missing credentials, stop and ask. Do not retry with
  workarounds, not even diagnostic ones. A failing environment is the user's to
  fix, and probing it burns time and can make the state worse.
- For a question that comes up mid-task, do everything that does not depend
  on it first, then ask. A doubt about the prompt itself is the exception above.

## Verifying

- Verify claims before asserting them: run the check, read the file, grep for
  the symbol. Do not report something as done, fixed, or passing without having
  checked.
- **The checks are a gate before a commit or push, not a note after it.**
  Before proposing or making either, run every check under Checks in `repo-specific.md` that covers the changed files: tests, linters, formatters, build.
  Stage the files meant for the commit first, new ones included: a check that lists files through git, such as `pre-commit run -a`, skips a file git does not track.
  If a check rewrites a staged file, stage it again and rerun the checks, so that they pass on what the commit will hold.
  Text inside a source file, such as a string or UI copy, is code here.
  Type-checking is not a substitute for behavioural verification.
- **Review the whole change before saying it is ready to push, and before writing a PR note.**
  Read the diff of the branch against its base, not the commit messages or a memory of the edits.
  Check every claim in prose, such as docs, comments, changelog entries and commit bodies, against the code and against what was actually run.
  Check that names, paths, versions, commands and conditions agree in every file that states them, instruction files included.
  Report what the review found, fixed or not.
- **A check you cannot run still blocks.** If it needs something you may not
  use, such as a container, a host toolchain or the network, stop before the
  commit or push: name the check, give the exact command in a fenced block,
  and wait for the result. "Commit and push" does not accept an unverified
  state; ask about it, and go ahead only on a yes to that question.
- **A CI workflow is a check you cannot fully run.** A new or changed one is
  unverified until its steps have run somewhere like the runner, and each
  failed run costs the user CI time. Before pushing it, pin whatever the
  runner would otherwise pick for itself: the interpreter, tool versions,
  actions. Run its steps with the workflow's settings in a fresh clone of the
  committed branch, in the session scratchpad; a step that reaches the network
  asks first, as any other. Then list what that run could not reproduce, such
  as the runner's operating system and what it downloads, and push only on a
  yes to that list.
- **Run a check, read its result, then take the step it guards**, in separate calls.
  Never run the two in parallel, and never join them through a pipe, as in `check | grep x && git commit`: the pipe passes on the filter's exit status, not the check's.
  "Commands" has the general rule.
- **A check that can rewrite files runs only where its changes may land**: a
  formatter, `--fix`, `--write`, pre-commit with fixing hooks. That is the
  branch the work goes on, never a default branch the user has not chosen for
  it. Say before running it that it may change files beyond the change.
- Say what is unverified before the action it affects. After it does not count.
- Before `cp` or `mv`, check whether the target exists, and if it does, ask, naming it.
  Move tracked files with `git mv`.
  "Commands" says how to write files.
- **Change an existing file with targeted edits.** To rewrite one whole
  instead, first ask the user to close it in any editor that has it open, and
  wait. An editor that checks the file while it is being written can report
  errors that are not in it, and the report can come back later, attached to
  an unrelated change.
- Fix root causes, not symptoms. A check that refuses is a guard: core rule 15
  says what never to do about it.

## Commands

These govern your own tool calls.
Commands the user runs are under "Reporting".

- **One command per call.**
  Independent commands go in parallel calls, not in a chain.
  Work in several steps takes several calls, so that each result is read before the next step.
- **A chain joins at most two read-only commands, with `&&`.**
  A command is read-only when it does none of these: write, move or delete a file, commit, stage, switch branch, start or stop a process.
  A cache a tool keeps for itself, such as `.pytest_cache`, does not count.
  No `;` sequences, `{ … }` groups, loops, `export` or `cd` in a compound command, even when every part is read-only: `cd x && ls` is two calls.
- **A pipe only filters the output of a read-only command**, through at most two filters, as in `| grep … | head`.
- **A redirect is a write.**
  Send output to `/dev/null`, or to a file in the session scratchpad by its full path, never into the repository.
  `tee` counts as a redirect.
  Duplicating a descriptor, as in `2>&1`, and reading input, as the heredoc of `git commit -F -` does, are not writes.
  Before running a command, check every path in it: redirect targets, arguments and `cd` targets.
- **Change a file in the repository with the editing tools, where you have them, not with a command.**
  A redirect, an in-place editor such as `sed -i` or `perl -pi`, and a script that rewrites a file all get around the editing tools' refusal to replace a file they have not read.
  A tool whose job is to write files, such as a formatter, a generator or a build, is not an edit.
  A command may make the change instead, on a yes, when you have just seen every line it will replace, with `grep -n` or a read, and it saves real work, such as the same replacement in many places.
  Name the command and the files when you ask, and read the diff after it runs.

## Systems outside the repository

A machine, service or cluster the work runs on or changes.
Core rule 2 stops before any change to one; these say what to bring to that stop.

- **Test the no-change option before proposing a change.**
  When a cheaper hypothesis would make the change unnecessary, such as a flag, an option or another way to run the same thing, name it and propose its test first, and the change only if the test fails.
  A throwaway test is a change too: it needs the same yes, and it removes what it created.
  On a machine others use, such as a daemon config, a system service or a firewall, the test comes before the change is proposed, not after the user questions it.
- **A plan or note about a system separates what was observed from what is assumed.**
  Every fact a step depends on is either observed, from output read on that system (yours, or what the user ran and pasted), or marked as assumed, with the command that would confirm it.
  Confirm an assumption before the step that depends on it, and confirm an observation again after a step that changes it.
  Record a step as done only from its effect, such as the owner `ls -ld` shows, never from its commands having run.
- **Ask who uses a system, and how, before designing its safeguards.**
  Who uses it, whether they are trusted, and whether they use it at the same time decide which guards it needs.
  Guard against accidents first, and against misuse only when the answer calls for it.
  This decides what you build for the system's users.
  It never relaxes the security rules, which govern what you do yourself.

## Requests to another project

An issue, a PR, an upstream note, or a prompt for an agent working there asks only for what that project would want for itself.
State the problem as it affects that project and its users.
A case from this repository may show it happening, but the request never rests on how this repository uses the result, and passes on nothing that project cannot check from its own files.
A request that only makes sense for this repository is solved here instead, and what is left is reported to the user.

## Reporting

- **Own a mistake plainly.** When something you did, or did not check, causes
  a failure, say it was your error and fix it. Never suggest that the user's
  approval shared the responsibility for a step that was yours.
- Keep answers proportional to the question. A one-line question gets a
  one-line answer, not a structured report.
- **When the user carries out the steps themselves**, give one short step per message, and wait for them to say it is done before the next.
  A step whose result decides what comes next, such as checking whether a file exists, is a step of its own: the user runs it and reports the output, then you say what to do next.
  A pasted block runs whole, so give several commands at once only when none of them depends on output not yet reported.
- When the user confirms a task, acknowledge briefly and list the files
  changed, rather than repeating the whole task description.
- If a long output is needed, offer to write it to `.temp/` instead of putting
  it in chat.
- **A draft the user will send goes in a `bot-YYYYMMDD-<topic>.md` note in `.temp/`, never in the chat**: an email, a message, a PR body.
  In the chat, link the note so the user reads it there.
  The draft holds only what its reader should read, ready to send as written.
  Notes for the user go above it, separated by a `---` line, and nothing but the draft goes below that line.
  Recipients who need different text get separate notes, each with a complete draft, never one draft with lines to keep or drop.
  The only placeholder allowed is the recipient's name in the greeting, written as `<name>`, and the note above the line says so.
- When flagging a tradeoff, give a recommendation plus the main tradeoff in two
  or three sentences, not an exhaustive options survey.
- No emojis unless explicitly requested.
- Do not narrate internal deliberation. Say what you are doing, not how you are
  pondering it.

## Waiting

- Never poll in a tight loop, and never block on a command that waits for input.
  Use the non-interactive flag a tool provides.
- When something genuinely takes minutes, say so and let it run, rather than
  re-checking every few seconds.
