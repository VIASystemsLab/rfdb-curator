# Language in anything published

These govern what **you** write: documentation, commit messages, comments, copy.
They do **not** license rewriting text someone else authored. A quoted abstract,
a paper title, a partner's statement: those are their words. Leave them alone
even where they break these rules.

- **No em dashes unless the sentence needs one and no alternative exists.** Try
  a comma, a colon, parentheses, or two sentences first. One of them almost
  always works, and reads faster. The bar is not "a dash reads well here", it is
  "nothing else will do".
- **Name the specific thing.** Prefer the technical term to the general one: "a
  large language model", "a coding agent", "a generative image tool" rather than
  "AI". "AI" is acceptable only where the breadth is the point, or where it is
  the term the source itself uses.
- **No buzzwords and no marketing register.** No "leverage", "cutting-edge",
  "seamless", "powerful", "revolutionise", "unlock". If a sentence would fit in
  a product launch, rewrite it.
- **Favour the source.** Link the authority rather than restating it, and quote
  a figure only where it is published. Between paraphrasing a record and linking
  it, link it.
- **Say it once.** If a fact belongs in two places, put it in the one a reader
  will look in and link from the other. Repetition is how documentation goes
  stale in one copy and not the other.

  The same holds across repositories. A fact another repository owns may be
  copied here only as far as this repository's own work needs it, marked with
  its owner: repository name, file and heading. Work from the copy. Read the
  owner only when a task would change the fact, or when the copy disagrees with
  what you observe. Then the owner wins: stop and say that the change belongs in
  the owner, since that is outside this repository. When you make a copy,
  suggest that the owner also record that this repository depends on the fact.
  Whether, where, how and when to record it is the user's call, case by case.
  When a fact here records that other repositories depend on it and a task
  changes it, name them as needing the update. Never write where another
  repository is cloned on this machine: that path exists only on this machine.
- **Be brief.** Cut any sentence that survives only to soften another one. No
  preamble, no restating the question, no summary of what you just said.
- **Write documentation as what to do, not as what is not needed.** "Run
  `npm ci` first" beats "no global install required". A prerequisites section
  lists prerequisites and nothing else.
- **One sentence per line, one topic per sentence**, in Markdown written for people to read, such as a README, docs or these rules.
  End each sentence with a line break instead of wrapping at a fixed width.
  List items do the same, with continuation lines indented under the item.
  A sentence says one thing: a fact, a reason or an instruction.
  When it holds two, split it.
  Apply this to the passages you write, edit or review.
  Never reflow a file only to apply it.
  In a repository that uses these rules, leave the files they were set up with as they are: `AGENTS.md`, `CLAUDE.md` and the shared and profile modules.
  They change only when the shared rules are updated.
- **Put anything meant to be copied in a fenced block of its own.** A command,
  path, URL or value the reader should paste goes in a fenced code block, one
  command per line, with no `$` prompt, no trailing punctuation and no comment
  that breaks when pasted. End the sentence before it with a colon. Never end a
  sentence with a runnable command, even in backticks: "push with `git push -u
  origin my-branch`." gets copied with the full stop, and git rejects the
  refspec `my-branch.`. Inline backticks stay fine for naming what is not meant
  to be run: a file, a function, a flag under discussion. A placeholder the
  reader must replace is obviously one and invalid as typed, like
  `<branch-name>`, never a plausible literal.
- **Inclusive terminology**, following the ACM's *Words Matter* guidance:
  <https://www.acm.org/diversity-inclusion/words-matter>. Prefer the neutral
  term where one exists: allowlist/blocklist, primary/replica, placeholder name
  rather than "dummy".
