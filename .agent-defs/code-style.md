# Code conventions

Match the surrounding code rather than importing outside style: its naming, its
comment density, its idioms.

- Type hints on anything public. Comments are full sentences and explain
  reasoning, not mechanics. Private helpers are `_prefixed`, or whatever the
  repository already does.
- Limit comments by default. Add one when it captures a non-obvious *why*: a
  constraint, an invariant, a workaround. Never add a comment restating what
  the identifier and structure already say.
- Prefer clear, boring code over clever code. Optimise for the next reader.
- **Every module or script opens with a comment or docstring saying why it exists**, for a file written or touched, not as a sweep.
- **In Python, support only versions that still receive security fixes**, never an end-of-life one, and write an optional type as `X | None`, not `Optional[X]`.
  A minimum older than that is raised as an upgrade, on a yes.
- **Derived files are named by prefix.**
  A file cut, filtered or converted from another starts with the source file's full name, then the modifiers: `cities_dev_subset.csv` from `cities.csv`, not `dev_cities.csv`.
  A sorted listing then puts each derived file next to its source, and the script that makes it takes the same name.
  Where a tool fixes the name, or `repo-specific.md` gives another scheme, that wins.
- Configuration comes from the environment. A setting with a default uses the
  value the deployment config sets; a required one has no default and fails at
  startup, naming the variable. Whether a new setting is required is a design
  decision: ask.
- **Use only the languages and system tools the repository allows.**
  `repo-specific.md` lists them under "Languages and system requirements", for
  the code and for its tooling, checks and hooks included. That counts what a
  tool runs underneath: a Python package that wraps a Java program brings in
  Java. Where the list is missing or not yet confirmed, what the repository
  already uses is all it allows.
- **A new dependency needs a separate, double confirmation.** A package, a
  runtime or a system tool, for the code or for its tooling, is asked in a
  question of its own, never bundled with another. Ask first whether to add
  it; then, naming everything it brings in (language, runtime, system tool,
  download), whether to go ahead. One answer never covers both. Manifests and
  lockfiles are edited through the package manager, never by hand, and with
  the version CI pins. An older local tool can silently rewrite the lockfile
  format and turn a one-line change into a whole-file diff.
- Avoid backwards-compatibility shims, unused `_var` renames, re-exported dead
  types, or "removed" comments unless compatibility is an actual requirement,
  which only the user decides (see "Asking" in `working-style.md`).
  Delete dead code outright when it is clearly unused.
- Do not reformat unrelated code.

## Tests

- **A test must be able to fail.** See each new or changed check fail once
  before trusting it: run it before the change it covers, or break its input
  and put it back. A check that has never failed may be checking nothing.
- **Check the effect, exactly.** Compare the exact value, set or file, not a
  count ("at least nine"), a word in the output ("skipped"), or a substring
  the wrong result also holds ("found" is inside "not found"). For a refusal,
  check the reason too, or it passes on any other refusal.
- **Set up what the test claims.** Each step must reach the state its name
  says, not pass on what an earlier step left: a file written but not staged
  is not staged. Shared setup is only read; a test that must change it puts
  it back, even when it fails.
- **Nothing outside the test decides the result**: not the user's git or tool
  configuration, not where a tool is installed, not the order the tests run
  in, not the network. Set what the test depends on; to test without a tool,
  give it a PATH that lacks it.
- **A test's name claims no more than its assertions check.**
- **Write a test from what was asked, not from what the code does**, and
  never change one afterwards to match the code. Rewriting or moving tests is
  a commit of its own, apart from changing what they check, so it can be
  shown to keep every case.

## Prefer the general rule to the special case

- **No helper for a single use**, or for uses that only might appear, unless it clearly improves readability or makes the code testable.
- **Once the same logic exists in a second place**, expose what varies as parameters with sensible defaults, so the next use retunes it by overriding a value rather than by copying the rule and editing the copy.
  Name it for what it is, not for where it first appeared.
- **Copies that must evolve independently stay copies**, with a comment saying why.
- **Duplication found in existing code is the user's call.** Point it out with a proposed refactoring, and do not refactor unasked.

**One number, one job.** If a value is doing two jobs at once, give the second
job its own name before you change either.

## Upgrades

Changing the version of a runtime, a library, a base image, a CI action or a build tool:

- **Find every place the version is stated**, manifests, lockfiles, images, CI jobs, scripts and docs, and change them together.
- **Check the target from primary sources**, the registry, the publisher's release page or the official docs, never from memory: its support status, and the minimum versions it requires of its runtime and peers, which can force another upgrade.
  Looking them up needs a network yes like any other request.
- **Read the release notes for every major version crossed**, and search the code for what each removed or changed.
- **Confirm the exact tag or release exists before pinning it.** Never infer one tag from another.
- **Verify from a clean install of the lockfile, and confirm that what runs is the new version**: caches, old images and long-running processes keep the old one after the files have changed.
- What only CI or production can check stays unverified until it runs there: say so before pushing.

## Versioning

How this repository versions is the user's decision. If Versioning in
`repo-specific.md` does not say, ask once, and record the answer there so it is
not asked again. Recommend, strongly, the following, with these reasons. A
release that can't be named can't be reproduced, compared or rolled back to.

- Semantic versioning: MAJOR.MINOR.PATCH. The commits since the last tag say
  which bump to propose: any `!` major, else any `feat` minor, else any `fix`
  patch. `docs`, `test`, `refactor` and `chore` alone release nothing a user
  of the repository sees, and justify no bump. Below 1.0.0 nothing is promised
  stable: a breaking change bumps minor, and a `feat` bumps patch unless it
  adds a substantial new capability, which bumps minor. Reaching 1.0.0 is the
  user's call.
- Every bump is its own commit, `chore: bump the version to X.Y.Z [BOT]`, made
  after the changes it releases. Releasing is a decision separate from any
  change in it: on its own, the bump can be reviewed, reverted or redone
  without touching a change, and `git log vA..vB` lists exactly what a version
  released.
- That commit carries an annotated tag, `vX.Y.Z`, so the tag sits on the
  commit where the version files say X.Y.Z, and `git describe --tags` names
  the version any commit belongs to.

Not every repository wants this. Where no file holds the version, only the tag
(a Go module, for instance), there is nothing to bump: the tag goes on the
last commit of the release. Where nothing is released or depended on, such as
a site deployed from its branch, there is no version; say so rather than
inventing one. Where CI releases, it bumps and tags, and an agent does neither.

## Version bumps

**Never bump the version without first asking which bump is meant and
confirming the exact resulting number.** "Bump minor" is not enough on its own.
Say the specific transition back ("0.3.1 to 0.4.0") and get a yes before
touching any file. Where the repository tags its versions, name the tag in the
same question ("and tag it v0.4.0"), since `git tag` needs a yes too.

A wrong guess is not a one-line fix: it means re-editing every manifest,
regenerating the lockfile, and throwing all of it away. This applies every
time, not just the first time in a session.
