# devflow in detail

What the skill holds, what each part is for, and what it does not do. The short version is the [README](../README.md).

## What is inside

| Part | What it holds |
|---|---|
| [`SKILL.md`](../skills/devflow/SKILL.md) | The reply rules, the stance, sizing, the nine steps and the report formats. 260 lines, always loaded |
| [`references/`](../skills/devflow/references) | Thirteen files read only when the work touches them: planning, code quality, backend, testing, frontend design, award-level pages, visual engineering, search visibility, security, shipping, operations, docs, tools |
| [`scripts/`](../skills/devflow/scripts) | Four standard-library Python scripts, below |
| [`assets/templates/`](../skills/devflow/assets/templates) | PRD, plan, `CLAUDE.md`, README, status and decision-log templates |
| [`evals/`](../skills/devflow/evals) | Eight cases with fixtures and graders |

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
| Monitoring, incidents, cost, backups, analytics, handover | `references/operations.md` | Not covered by an eval |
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
