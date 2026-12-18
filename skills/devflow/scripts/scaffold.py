#!/usr/bin/env python3
"""Create the project files the devflow workflow relies on.

Usage:
    python scaffold.py [project_root] [--spec] [--readme KIND] [--hook] [--name NAME]

Always creates CLAUDE.md, docs/STATUS.md and .env.example, and adds missing
entries to .gitignore.

  --spec          also create docs/PRD.md, docs/PLAN.md and docs/DECISIONS.md
  --readme KIND   also create README.md; KIND is personal, oss or internal
  --hook          install a git pre-commit hook that blocks commits containing
                  secrets (a copy of preflight.py run with --staged)

Existing files are never overwritten.
"""

import argparse
import datetime
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "assets" / "templates"

# template file -> destination, relative to the project root
BASE = {"CLAUDE.md": "CLAUDE.md", "STATUS.md": "docs/STATUS.md", "env.example": ".env.example"}
SPEC = {"PRD.md": "docs/PRD.md", "PLAN.md": "docs/PLAN.md", "DECISIONS.md": "docs/DECISIONS.md"}
README_KINDS = ("personal", "oss", "internal")

HOOK_MARKER = "devflow-preflight"
HOOK_SCRIPT = f"""#!/bin/sh
# Installed by the devflow skill (scaffold.py --hook).
# Blocks a commit when the staged changes contain a secret or a .env file.
# For a false positive, add the comment `devflow:allow` to that line.
hook_dir=$(dirname "$0")
if command -v python3 >/dev/null 2>&1; then py=python3; else py=python; fi
exec "$py" "$hook_dir/{HOOK_MARKER}.py" --staged
"""


def render(text, name):
    today = datetime.date.today().isoformat()
    return text.replace("{{PROJECT_NAME}}", name).replace("{{DATE}}", today)


def update_gitignore(root):
    wanted = [line.strip() for line in (TEMPLATES / "gitignore.txt").read_text().splitlines() if line.strip()]
    path = root / ".gitignore"
    existing = path.read_text().splitlines() if path.exists() else []
    have = {line.strip() for line in existing}
    missing = [entry for entry in wanted if entry not in have]
    if not missing:
        return []
    body = "\n".join(existing)
    if body and not body.endswith("\n"):
        body += "\n"
    path.write_text(body + "\n".join(missing) + "\n")
    return missing


def install_hook(root):
    """Return a (status, message) pair describing what happened."""
    result = subprocess.run(["git", "rev-parse", "--git-path", "hooks"], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        return "skipped", "pre-commit hook: not a git repository. Run `git init`, then rerun with --hook."
    hooks = (root / result.stdout.strip()).resolve()
    hooks.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SKILL / "scripts" / "preflight.py", hooks / f"{HOOK_MARKER}.py")

    hook = hooks / "pre-commit"
    if hook.exists() and HOOK_MARKER not in hook.read_text(errors="replace"):
        return "kept", (f"{hook.relative_to(root)} already exists and was not changed. "
                        f"To add the secret check, call this from it:\n"
                        f'         python3 "$(dirname "$0")/{HOOK_MARKER}.py" --staged || exit 1')
    hook.write_text(HOOK_SCRIPT)
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return "created", f"{hook.relative_to(root)} (secret check on every commit)"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", nargs="?", default=".", help="project root (default: current directory)")
    parser.add_argument("--name", help="project name (default: folder name)")
    parser.add_argument("--spec", action="store_true", help="add docs/PRD.md, docs/PLAN.md, docs/DECISIONS.md")
    parser.add_argument("--readme", choices=README_KINDS, help="add README.md from the template for this kind")
    parser.add_argument("--hook", action="store_true", help="install the pre-commit secret check")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 1
    name = args.name or root.name

    files = dict(BASE)
    if args.spec:
        files.update(SPEC)
    if args.readme:
        files[f"README.{args.readme}.md"] = "README.md"

    for template, dest in files.items():
        target = root / dest
        if target.exists():
            print(f"kept     {dest} (already exists)")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render((TEMPLATES / template).read_text(), name))
        print(f"created  {dest}")

    added = update_gitignore(root)
    if added:
        print(f"updated  .gitignore (+{len(added)} entries)")

    if args.hook:
        status, message = install_hook(root)
        print(f"{status:8} {message}")
    elif not (root / ".git").exists():
        print("note     not a git repository yet: run `git init`")
    return 0


if __name__ == "__main__":
    sys.exit(main())
