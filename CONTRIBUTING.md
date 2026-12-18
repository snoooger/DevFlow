# Contributing

Changes are welcome when they make an agent behave better on a real task. A rule earns its place by changing an outcome in an eval, not by sounding right.

## Before you open a pull request

1. Keep `SKILL.md` under 500 lines and its description under 1024 characters. Detail belongs in `references/`.
2. Run the checks from the repository root:

   ```bash
   python3 skills/devflow/scripts/md_check.py .
   claude plugin validate .
   ```

3. If you change behaviour, add or update a case under `skills/devflow/evals/` and say in the pull request what the case showed before and after. [docs/EVALS.md](docs/EVALS.md) explains the layout.
4. State facts about tools, browsers and search engines with a source and a date. They go stale.

## What gets declined

- Rules written in capitals with no reason attached.
- Checklists an agent would follow without reading the code in front of it.
- A new reference file where three lines in an existing one would do.
- Claims about results that no eval in this repository measured.
