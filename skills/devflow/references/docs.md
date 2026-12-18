# Documentation: README, code comments, commits, PRs, decisions, status

Contents: [README](#readme) · [Markdown mechanics](#markdown-mechanics) · [One home per fact](#one-home-per-fact) · [In the code](#in-the-code) · [Generated prose](#generated-prose) · [Commits](#commits) · [Pull requests](#pull-requests) · [Decision records](#decision-records) · [Status notes](#status-notes) · [CLAUDE.md](#claudemd) · [Going public](#going-public)

## README

A reader arrives with one question: is this for me? Order the README so they can answer it and leave as early as possible.

1. **Name and one line** saying what it is and who it is for. Under 120 characters, and identical to the repository description.
2. **What it looks like in use**: a short code example with its output, or a screenshot or recording of the real product. Never rely on an image alone for information the reader needs.
3. **Limitations and status**, near the top: what it does not do, what is unfinished, when not to use it.
4. **Quickstart**: from nothing to running, copy-pasteable, five steps or fewer.
5. **Usage** for the common cases.
6. **Configuration**, **how it works**, and the rest, with detail pushed to `docs/`.

Which sections exist depends on the kind of project. `scaffold.py --readme` has a template for each.

| Kind | Include | Leave out |
|---|---|---|
| **Open-source library or tool** | Install, usage, API or link to it, contributing, license, badges that are wired to something real | |
| **Personal or portfolio project** | Live demo link, what it does, the stack **with the reason for each choice**, how it works, what was hard and what you learned, how to run it locally | Contributing guide, badges for their own sake |
| **Internal tool** | Owner, where to get each environment variable, how to run and deploy, symptom / cause / fix for known failures | Badges, license, marketing |

Rules that separate a good README from a long one:

- **Every command has been run**, from a clean checkout, by you, after the last change to it.
- **No claim without a way to check it.** No "blazing fast" or "production-ready". A benchmark comes with the command that reproduces it.
- **Nothing invented**: no fake badges, user counts or testimonials. Planned features go under a roadmap heading, never under features.
- **As short as it can be.** Overflow goes to `docs/`.
- **No empty headings.** If a section has no content yet, it does not exist yet.
- **Updated in the same commit** as the behaviour it describes.

**A public README is visual-led, like a landing page.** A banner, a results graphic, a screenshot of the output and a diagram of the flow carry it; each is generated in code (SVG) or captured from the real product, in one visual style, with alt text. Words are captions: aim under 350 words, with install in the first screen and everything else linked from `docs/`.

What the most-starred READMEs have in common, in the order a visitor meets it: a name and one line; proof within the first screen (output, screenshot or recording); a way to try it in under a minute; an honest "what this is not"; and, where alternatives exist, a short table of how this differs from them. Everything else is behind a link.

A project with more than a handful of modules also gets `docs/ARCHITECTURE.md`: one diagram (Mermaid, so it lives in the repository as text), the parts, and how a request or job flows through them.

Companion files for a public repository, each only when it has real content: `LICENSE` (ask the user which; never pick silently), `CONTRIBUTING.md`, `CHANGELOG.md`, `SECURITY.md`.

## Markdown mechanics

Tidy Markdown is mostly consistency. These are checked by `python <skill-dir>/scripts/md_check.py <file or folder>`:

- One `#` title per file. Headings go down one level at a time and are never skipped. No empty section. No two headings with the same text in one file.
- Every fenced code block names its language (`bash`, `json`, `text` for plain output). A command block holds only what the reader types, without a prompt character, so it can be copied.
- Links between files in the repository are relative and resolve. Images have alt text.
- No placeholder left behind: `{{NAME}}`, `TODO`, `lorem ipsum`, `coming soon`.

And these by eye:

- Sentence-case headings that say what the section holds. A reader scanning only the headings should get the outline.
- A table for a comparison across the same attributes; a list for a sequence or a set; a paragraph for reasoning. Not a table for layout, not a list for prose.
- A table of contents once the file passes about a hundred lines, and only then.
- Long output, logs and rarely needed detail go inside `<details>`.
- One idea per paragraph, three or four sentences at most. Bold for the one term a scanner must not miss, not for emphasis.
- Follow the repository's own Markdown lint configuration where it has one.

## One home per fact

A fact written in two places will be right in one of them. Environment variables are defined in `.env.example` with a comment each, and other documents link there. Commands live in `CLAUDE.md` or the package scripts, and the README shows only the few a newcomer needs. When you are unsure whether a document still matches the code, say so in the document or your report; do not present it as current.

## In the code

Names and types are the first documentation. Before writing a comment, try a better name or a more precise type.

Write:

- A doc comment on a public function, class or module **for what its name and signature do not already say**: units, ranges, side effects, errors, what happens with empty or missing input. Use the language's standard doc format so editors show it.
- The reason behind anything surprising: why this order, why this number, why not the obvious way.
- Warnings: a hidden assumption, a known limit, a link to the issue that explains a workaround.
- One usage example for an interface whose use is not obvious.

Do not write:

- A comment that says what the next line does.
- How the code got here: "fixed", "now uses", "previously", "as requested". That is what commit messages are for.
- Commented-out code. Git has it.
- A `TODO` for something you could do now. If it must wait, say what and why, and put it in *Later* in the plan.

Match the documentation style already in the repository.

## Generated prose

Readers recognise text nobody thought about. The marks:

- praise-words and significance ("powerful", "seamless", "robust", "plays a crucial role");
- a clause tacked on with "-ing" to say why something matters;
- "not X, but Y" and "it's not just X, it's Y";
- lists of exactly three;
- a bold label followed by a sentence that repeats it;
- a setup, a colon, then the reveal;
- a closing line that restates what was just said;
- Title Case Headings, emoji as bullets, dashes for rhythm;
- intensifiers and hedges on every claim.

One of these is a choice. Many together is a tell. The test for any sentence: could it be moved to another project unchanged? If so it carries no fact about this one. Replace it with the fact, or delete it.

## Commits

- Follow, in order: the project's stated rules; the pattern in `git log`; Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`).
- The subject states the outcome ("reject expired reset tokens"), not the files touched or the activity ("update auth.ts", "fix bug").
- The body says why, and anything a reviewer would otherwise have to ask.
- One slice, one commit. If you cannot describe it in one line, it is doing two things: split it.
- Stage files by name. Never `git add -A` or `git add .`: that is how secrets and stray files get committed.

## Pull requests

The description is a cover note for the reviewer, not a log of the files. If the repository has a template, use it. Otherwise:

- what changes for a user or caller, and why;
- how it was verified (commands and results);
- risk: can it be undone easily, and what else it could affect;
- what was deliberately left out.

Size it by how much the reviewer has to decide, not by line count.

## Decision records

`docs/DECISIONS.md`, newest first. Record a decision when it would be expensive to reverse or when a future reader will ask "why is it like this?". Each entry: date, status, context, decision, alternatives considered, consequences, and **who decided** (the user, or you with their approval, or you alone). A decision the user made against your recommendation is recorded with both positions. When a decision changes, add a new entry that supersedes the old one; do not delete history.

Do not write a record for something a test or a lint rule could enforce instead. Choose the cheapest thing that will stop the mistake recurring.

## Status notes

`docs/STATUS.md` is a dated handoff to whoever opens the project next, including you with no memory of today.

- What is done and verified.
- What is in progress, and exactly where it stopped.
- What comes next.
- **What was tried and abandoned**, and why, so it is not tried again.
- What is unverified or known to be broken.
- Decisions made this session and whose they were.

Keep it short and overwrite it each session; it is not a diary. Do not repeat what the plan or the decision log already says.

## CLAUDE.md

Holds what an agent cannot find by reading the code: the commands, the unwritten conventions, the reason behind a choice, the trap no config file admits to, and any standing approvals. Keep it under about 150 lines. Anything discoverable from the repository does not belong in it.

## Going public

Before a repository is made public or announced:

- **History is clean.** Scan every commit, not only the current tree, for secrets and private data. A secret that was ever committed is rotated, whether or not the history is rewritten.
- **A stranger can run it.** Clone into an empty folder on a clean machine or container and follow the README word for word. Fix the README until that works.
- **The first screen sells it honestly.** Name, one line, and a real screenshot or short recording above the fold. Then what it does not do.
- **The owner chose the license.** No license means nobody may legally use it; say so and ask.
- **The repository page is filled in.** Description (the README's one line), topics, a link to the demo, a social preview image.
- **There is a release.** A version tag and a changelog entry written for users.
- **Community files only if they will be honoured.** Issue templates, `CONTRIBUTING.md`, `SECURITY.md`, a code of conduct: each is a promise to respond.
- **CI is green and visible** if there is a badge for it.
- **The announcement is specific.** The problem, a demo, how it differs from what exists, the known limits. No invented numbers, no fake stars or accounts. Honest limits earn more trust than claims.

What makes a project spread cannot be scripted. What can be controlled is that a visitor understands it in ten seconds and has it running in two minutes.
