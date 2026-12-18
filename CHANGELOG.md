# Changelog

Notable changes to the skill. Versions follow [Semantic Versioning](https://semver.org/).

## 1.0.0 - 2026-12-18

First public release.

### Added

- `SKILL.md`: reply rules, five stance rules, three work sizes, a nine-step workflow with three gates, debugging, stop-and-ask and report formats.
- Thirteen reference files, read only when a slice touches their surface: planning, code quality, backend, testing, frontend design, award-level pages, visual engineering, search visibility, security, AI automation, shipping, docs and tools.
- `scripts/preflight.py`: finds and runs the project's lint, typecheck, test, build and dependency-audit commands.
- `scripts/scaffold.py`: writes `CLAUDE.md`, PRD, plan, README, status and decision templates, and an optional pre-commit hook.
- `scripts/seo_check.py`: reads a URL, built folder or HTML file the way a crawler that runs no scripts would.
- `scripts/md_check.py`: finds broken relative links, skipped heading levels, unlabelled code blocks and leftover placeholders in Markdown.
- Eight eval cases with fixtures and graders under `skills/devflow/evals/`.
- Plugin and marketplace manifests, so the skill installs with `claude plugin install`.
