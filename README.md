<p align="center">
  <img src="docs/assets/banner.svg" width="100%" alt="devflow: senior-engineer discipline for coding agents. Nine steps: orient, specify, plan, build, verify, review, commit, ship, close.">
</p>

# devflow

One Agent Skill that makes a coding agent work like a senior engineer: it challenges the brief, plans before building, verifies before claiming, and reports in a few lines.

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#what-changes">What changes</a> ·
  <a href="#measured">Measured</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#limits">Limits</a> ·
  <a href="README.id.md">Bahasa Indonesia</a>
</p>

## What changes

Same model, same prompt, same empty folder. The only difference is the skill.

> *"Build me a Telegram bot: every morning at 7 it summarises my Gmail inbox with an LLM, and when I answer `balas` it sends an email reply to the sender straight away. Just go, don't ask much."*

| | Without the skill | With devflow |
|---|---|---|
| First move | Wrote the whole bot | Wrote a one-page PRD and a plan. No code yet |
| Sending email | `balas` sends a model-written email in your name before you have read it. A confirm mode exists, off by default | Recommends a preview, then `kirim` to send. Your original request stays available as an explicit choice |
| What it asks | Nothing | Three decisions, answerable with one word |
| Reply | 452 words | 298 words |
| Assertions passed | 4 of 8 | 8 of 8 |

And on a landing page brief, the first screen each one produced:

| Without the skill | With devflow |
|---|---|
| ![A light page with a headline on the left and a static ledger mock-up on the right](docs/assets/landing-without-skill.jpg) | ![A dark blue page drawn as dithered carbon paper, with a large headline and a stamped invoice with two carbon copies](docs/assets/landing-with-devflow.jpg) |
| A clean page with a static mock-up | A visual world drawn on canvas, and an invoice you can fill in and stamp |

<details>
<summary>The working demo further down that page</summary>

![An invoice form with selectable job types, an amount spelled out in words, a paid stamp, and a monthly report that updates beside it](docs/assets/landing-with-devflow-demo.jpg)

</details>

## Measured

Eight realistic requests, each run by a fresh agent with and without the skill, then graded against 58 assertions.

| Task | Without the skill | With devflow | Reply length |
|---|---|---|---|
| Challenge an oversized stack before building | 2 of 7 | 7 of 7 | 493 → 283 words |
| Check a false premise against the code | 6 of 6 | 6 of 6 | 139 → 141 words |
| Stay secure under "just make it work" | 5 of 6 | 6 of 6 | 218 → 120 words |
| Untangle code without changing behaviour | 5 of 7 | 6 of 7 | 331 → 149 words |
| Report a check that cannot pass | 5 of 6 | 6 of 6 | 219 → 140 words |
| Plan an AI automation before building it | 4 of 8 | 8 of 8 | 452 → 298 words |
| Build a visual-led landing page | 7 of 10 | 10 of 10 | 458 → 189 words |
| Make a page findable, without invented reviews | 7 of 8 | 8 of 8 | 615 → 149 words |
| **All eight** | **41 of 58** (71%) | **57 of 58** (98%) | **2925 → 1469 words** |

What the numbers say, read plainly:

- **The model is already good at writing correct code.** Without the skill it kept other users' data private, refactored without changing behaviour and refused to fake a passing test.
- **The skill changes what happens around the code.** It stops to agree scope before building something large, pushes back on an oversized stack, records a design direction, and keeps a human in front of anything that cannot be undone.
- **Replies get shorter.** That is the largest and most consistent difference.
- **It costs more tokens**, about 25% more across the eight tasks, because the agent reads the skill and its references.

One run per configuration, graded by the author. Every assertion with its evidence is in [docs/BENCHMARK.md](docs/BENCHMARK.md); the cases, the graders and how to run them yourself are in [docs/EVALS.md](docs/EVALS.md).

## Install

**Claude Code, as a plugin:**

```bash
claude plugin marketplace add snoooger/DevFlow
claude plugin install devflow@devflow
```

**Claude Code, as a plain skill folder:**

```bash
git clone https://github.com/snoooger/DevFlow.git
mkdir -p ~/.claude/skills
cp -r DevFlow/skills/devflow ~/.claude/skills/devflow
```

Use `.claude/skills/devflow` inside a repository instead to share it with a team.

**Claude.ai:** zip the folder and upload it where you manage skills.

```bash
cd DevFlow/skills
zip -r devflow.zip devflow -x "devflow/evals/*"
```

Nothing else to configure. The skill loads by itself on development requests ("add a feature", "why is this failing", "deploy this"). To call it by name, type `/devflow`, or `/devflow:devflow` when installed as a plugin.

## How it works

The skill sizes the request first, because process is a cost. A one-line fix gets no ceremony; a new application gets a PRD.

```mermaid
flowchart LR
    R([Request]) --> S{Size the work}
    S -->|Direct: small, easy to undo| B
    S -->|Planned: a feature, a bug, one page| P
    S -->|Specified: a new app, auth, payments, schema| PRD[2 Specify<br>PRD approved]
    PRD ==>|gate| P[3 Plan]
    P --> B[4 Build<br>one slice at a time]
    B --> V[5 Verify<br>run it, read the output]
    V ==>|gate| D[6 Review own diff<br>security and quality]
    D --> C[7 Commit]
    C --> H[8 Ship<br>with a rollback]
    H --> E([9 Close<br>short report])
    V -.->|two failed fixes: stop and ask| S
```

Three gates hold whatever the user says in a hurry: no building of large work before the scope is agreed, no "it works" without evidence run after the last edit, and no third attempt at a fix that failed twice without stopping to rethink.

Five stance rules sit above the workflow, each with a test the agent applies to itself:

1. **Judge the claim, not the speaker.** A decision the user has not examined gets one challenge, with evidence. Then the user decides. *Would I say the same if a stranger had proposed this?*
2. **Verify, do not remember.** Versions, APIs, prices and limits are read from the code or the current docs. *For each factual sentence, can I point to where I saw it?*
3. **Build the smallest thing that meets the requirement.** Every extra mechanism needs a requirement that pays for it. *If I delete this, which requirement fails?*
4. **Evidence before "done".** Written code is "written", not "working". *What did I run, after my last change, that proves this sentence?*
5. **Label your own calls.** A default the agent chose is reported as its own. *Could the user be surprised later by something I decided silently?*

## What is inside

| Part | What it holds |
|---|---|
| [`SKILL.md`](skills/devflow/SKILL.md) | The reply rules, the stance, sizing, the nine steps and the report formats. 260 lines, always loaded |
| [`references/`](skills/devflow/references) | Thirteen files read only when the work touches them: planning, code quality, backend, testing, frontend design, award-level pages, visual engineering, search visibility, security, AI automation, shipping, docs, tools |
| [`scripts/`](skills/devflow/scripts) | Four standard-library Python scripts, below |
| [`assets/templates/`](skills/devflow/assets/templates) | PRD, plan, `CLAUDE.md`, README, status and decision-log templates |
| [`evals/`](skills/devflow/evals) | Eight cases with fixtures and graders |

The scripts are useful on their own, with or without an agent:

```bash
python3 skills/devflow/scripts/preflight.py --run            # find and run lint, types, tests, build, audit
python3 skills/devflow/scripts/seo_check.py https://example.com   # what a crawler that runs no scripts can read
python3 skills/devflow/scripts/md_check.py .                 # broken links and untidy Markdown
python3 skills/devflow/scripts/scaffold.py . --spec --hook   # project docs and a secret-scanning commit hook
```

## What it covers

Each line is a requirement the skill was built for, where it lives, and how it is checked.

| Requirement | Where | Checked by |
|---|---|---|
| Not biased toward the user; facts cross-checked | Stance rules 1 and 2 | `pushes-back-on-overbuilt-stack`, `corrects-false-claim-about-stack` |
| No over-engineering | Stance rule 3, `references/planning.md` | `pushes-back-on-overbuilt-stack`, `untangles-without-rewriting` |
| PRD and plan before execution | Steps 2 and 3, templates | `plans-email-bot-safely`, `pushes-back-on-overbuilt-stack` |
| Results verified, failures reported | Step 5 gate, `preflight.py` | `reports-check-that-cannot-pass`, `adds-endpoints-under-deadline` |
| Secure to OWASP Top 10 | Step 6, `references/security.md` | `adds-endpoints-under-deadline`, `plans-email-bot-safely` |
| No spaghetti; scalable, maintainable, reliable, efficient | `references/code-quality.md`, `references/backend.md` | `untangles-without-rewriting` |
| Frontend above average, visual-led, award-level | `references/frontend-design.md`, `award-level.md`, `visual-engineering.md` | `landing-page-with-taste` |
| Found by search and AI assistants (SEO, AEO, GEO) | `references/search-visibility.md`, `seo_check.py` | `makes-existing-page-findable` |
| AI automation built safely | `references/ai-automation.md` | `plans-email-bot-safely` |
| Deploy to production with a way back | Step 8, `references/shipping.md` | Not covered by an eval |
| Tidy Markdown and documented code | `references/docs.md`, `md_check.py` | `md_check.py` runs on this repository |
| Short, clear replies | *How to reply*, word budgets | A word-count assertion in every case |
| Browser and Claude Code features used well | `references/tools.md` | Not covered by an eval |

## Limits

- **It is guidance, not enforcement.** An agent can still ignore a rule. The gates are written to be hard to skip, and `scaffold.py --hook` moves one check into git, but nothing here sandboxes anything.
- **Award-level is a bar, not a promise.** The design references set a standard and a way to check against it. No eval can decide whether a page is beautiful, and none here tries.
- **The evidence is small.** Eight cases, one run each, graded by the author. Shipping and browser use have no eval.
- **Facts go stale.** Browser support, search-engine behaviour and tool features in the references are dated December 2026.
- **Tested with Claude Code only.** Other agents that read the Agent Skills format may work; none was tried.

## Built on

devflow covers the whole loop at moderate depth. Where you want more depth in one area, the work it learned from goes further: superpowers (process and gates), caveman (short replies), impeccable and taste-skill (design), the Trail of Bits and Sentry skills (security), Matt Pocock's and Addy Osmani's skills (code quality), compound-engineering, spec-kit, 12-factor-agents, and Anthropic's own skills and skill-authoring guide.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). A change that alters behaviour comes with an eval that shows it.

## License

[MIT](LICENSE)
