#!/usr/bin/env python3
"""Pre-commit checks for the devflow workflow.

Usage:
    python preflight.py [project_root] [--run] [--staged]

By default, looks at everything the next commit could contain (staged,
unstaged and untracked files) and reports:

  BLOCK  a secret in a known format, a .env file that git tracks or would
         add, a secret behind a public (client-side) variable prefix
  WARN   likely credentials, new dependencies to confirm, untrusted input in
         a GitHub Actions `run:` step, large files, a very large change
  INFO   the check commands detected for this project

  --run     also run the detected lint, typecheck, test, build and
            dependency-audit commands; a failure is reported as BLOCK
  --staged  look only at what is staged (used by the pre-commit hook)

Exit code is 1 if anything is blocked, otherwise 0. A clean result means no
known secret pattern was found. It does not mean the change is safe.

To accept a false positive, put the comment `devflow:allow` on that line.
"""

import argparse
import base64
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

MAX_FILES = 25
MAX_LINES = 1200
MAX_FILE_BYTES = 5 * 1024 * 1024
CHECK_TIMEOUT = 600
ALLOW_MARKER = "devflow:allow"

EXAMPLE_SUFFIXES = (".example", ".sample", ".template", ".dist")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "target", "vendor"}
LOCKFILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb", "poetry.lock",
             "uv.lock", "Cargo.lock", "go.sum", "composer.lock", "Gemfile.lock"}
CONFIG_GLOBS = ("*.yml", "*.yaml", "*.toml", "*.ini", "*.cfg", "*.conf", "*.properties", "*.tfvars",
                "Dockerfile*", "*.sh")
PLACEHOLDER = re.compile(r"(?i)your|example|placeholder|change[_-]?me|xxxx|dummy|sample|<|\$\{|\{\{|\*\*\*")
LOCAL_HOSTS = ("localhost", "127.0.0.1", "0.0.0.0", "host.docker.internal", "db", "postgres", "mysql",
               "redis", "mongo")

# Secrets with a recognisable format. Always BLOCK, in every file.
KNOWN_FORMATS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("API key (sk-...)", re.compile(r"\bsk-(?=[A-Za-z_\-]*\d)[A-Za-z0-9_\-]{20,}")),
    ("GitHub token", re.compile(r"\b(ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{36,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
    ("Stripe webhook secret", re.compile(r"\bwhsec_[A-Za-z0-9]{24,}")),
    ("Supabase secret key", re.compile(r"\bsb_secret_[A-Za-z0-9_\-]{20,}")),
    ("SendGrid key", re.compile(r"\bSG\.[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}")),
    ("npm token", re.compile(r"\bnpm_[A-Za-z0-9]{36}\b")),
    ("Telegram bot token", re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_\-]{33}\b")),
]
JWT = re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.(eyJ[A-Za-z0-9_\-]{10,})\.[A-Za-z0-9_\-]{10,}")
URL_PASSWORD = re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s:/@\"']+:([^\s@\"'/]{3,})@([^\s/:\"'?]+)")
PUBLIC_SECRET_NAME = re.compile(
    r"\b(?:NEXT_PUBLIC|NUXT_PUBLIC|EXPO_PUBLIC|REACT_APP|VITE|GATSBY|PUBLIC)_[A-Z0-9_]*"
    r"(?:SECRET|PRIVATE|SERVICE_ROLE|PASSWORD)[A-Z0-9_]*")
CRED_NAME = r"[\w.\-]*(?:api[_-]?key|secret|token|passw(?:or)?d|private[_-]?key)[\w.\-]*"
QUOTED_CRED = re.compile(rf"(?i)\b{CRED_NAME}[\"']?\s*[:=]\s*[\"']([^\"'\s]{{16,}})[\"']")
UNQUOTED_CRED = re.compile(rf"(?i)^\s*(?:export\s+|-\s+)?{CRED_NAME}\s*[:=]\s*([^\s\"'#]{{16,}})\s*(?:#.*)?$")
ACTIONS_UNTRUSTED = re.compile(
    r"\$\{\{\s*github\.(?:head_ref|event\.[\w.]*(?:title|body|message|name|ref|label|email|default_branch))\s*\}\}")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)")


class GitError(Exception):
    pass


def git(root, *args, check=True):
    result = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root, capture_output=True,
                            text=True, errors="replace")
    if check and result.returncode != 0:
        raise GitError(f"`git {' '.join(args)}` failed: {result.stderr.strip() or result.returncode}")
    return result.returncode, result.stdout


def is_env_file(name):
    base = Path(name).name
    return (base == ".env" or base.startswith(".env.")) and not base.endswith(EXAMPLE_SUFFIXES)


def is_example(name):
    return Path(name).name.endswith(EXAMPLE_SUFFIXES)


def file_lines(path):
    """Yield (line_number, text) for a text file small enough to read."""
    try:
        if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
            return
        data = path.read_bytes()
    except OSError:
        return
    if b"\0" in data:
        return
    for number, line in enumerate(data.decode(errors="replace").splitlines(), 1):
        yield number, line


def diff_lines(root, *diff_args):
    """Yield (file, line_number, text) for every line a diff adds."""
    _, diff = git(root, "diff", "--no-color", "--no-ext-diff", "--unified=0", *diff_args)
    current, number = None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            match = HUNK.match(line)
            number = int(match.group(1)) if match else 0
        elif line.startswith("+") and current:
            yield current, number, line[1:]
            number += 1


def added_lines(root, mode):
    """Yield (file, line_number, text) for the lines under review."""
    if mode == "tree":
        for folder, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in files:
                path = Path(folder) / name
                for number, line in file_lines(path):
                    yield str(path.relative_to(root)), number, line
        return
    if mode == "staged":
        yield from diff_lines(root, "--cached")
        return
    if mode == "head":
        yield from diff_lines(root, "HEAD")
        _, out = git(root, "ls-files", "--others", "--exclude-standard")
    else:  # a repository with no commit yet
        _, out = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
    for name in out.splitlines():
        for number, line in file_lines(root / name):
            yield name, number, line


def jwt_role(payload):
    try:
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        return data.get("role") if isinstance(data, dict) else None
    except (ValueError, UnicodeDecodeError):
        return None


def looks_real(value):
    return (not PLACEHOLDER.search(value) and re.search(r"[A-Za-z]", value) and re.search(r"\d", value)
            and "(" not in value)


def scan_line(name, line):
    """Yield (severity, label) for one added line."""
    for label, pattern in KNOWN_FORMATS:
        if pattern.search(line):
            yield "BLOCK", label
    for match in JWT.finditer(line):
        role = jwt_role(match.group(1))
        if role == "service_role":
            yield "BLOCK", "Supabase service-role key (bypasses row-level security)"
        elif role != "anon":
            yield "WARN", "JSON Web Token"
    if PUBLIC_SECRET_NAME.search(line):
        yield "BLOCK", "secret behind a public prefix (it would be shipped to the browser)"
    if is_example(name):
        return  # placeholders are expected here; only fixed formats and names are checked
    for match in URL_PASSWORD.finditer(line):
        password, host = match.group(1), match.group(2).lower()
        if host not in LOCAL_HOSTS and not PLACEHOLDER.search(password) and password.lower() not in ("password", "pass"):
            yield "BLOCK", "password inside a connection URL"
    match = QUOTED_CRED.search(line)
    if match and looks_real(match.group(1)):
        yield "WARN", "possible hardcoded credential"
    elif any(fnmatch.fnmatch(Path(name).name, glob) for glob in CONFIG_GLOBS):
        match = UNQUOTED_CRED.match(line)
        if match and looks_real(match.group(1)):
            yield "WARN", "possible hardcoded credential"


def scan_secrets(root, mode, findings):
    seen, allowed = set(), 0
    for name, number, line in added_lines(root, mode):
        if ALLOW_MARKER in line:
            allowed += 1
            continue
        for severity, label in scan_line(name, line):
            if (name, label) not in seen:
                seen.add((name, label))
                # The value is never printed: terminal output ends up in logs and transcripts.
                findings.append((severity, f"{label}: {name}:{number}"))
    if allowed:
        findings.append(("INFO", f"{allowed} line(s) skipped because they carry `{ALLOW_MARKER}`."))


def check_env_files(root, mode, findings):
    _, tracked = git(root, "ls-files")
    for name in tracked.splitlines():
        if is_env_file(name):
            findings.append(("BLOCK", f"{name} is tracked by git. Run `git rm --cached {name}`, add it to "
                                      f".gitignore, and rotate every key in it."))
    if mode == "staged":
        return
    _, untracked = git(root, "ls-files", "--others", "--exclude-standard")
    for name in untracked.splitlines():
        if is_env_file(name):
            findings.append(("BLOCK", f"{name} is not ignored, so `git add` would commit it. Add it to .gitignore."))
    if git(root, "check-ignore", "-q", ".env", check=False)[0] != 0:
        findings.append(("WARN", ".env is not ignored. Add `.env` to .gitignore."))


def check_size(root, mode, findings):
    files, lines = set(), 0
    for name, _, _ in added_lines(root, mode):
        if Path(name).name not in LOCKFILES:
            files.add(name)
            lines += 1
    if len(files) > MAX_FILES or lines > MAX_LINES:
        findings.append(("WARN", f"{len(files)} files and {lines} added lines in one change. "
                                 f"If it holds more than one behaviour, split it."))
    _, out = git(root, "ls-files", "--others", "--modified", "--exclude-standard")
    for name in sorted(set(out.splitlines())):
        path = root / name
        if path.is_file() and path.stat().st_size > MAX_FILE_BYTES:
            findings.append(("WARN", f"{name} is {path.stat().st_size // (1024 * 1024)} MB. "
                                     f"Large files usually do not belong in git."))


def content_at(root, name, mode, old=False):
    """Text of a file in HEAD (old), in the index (staged mode) or on disk."""
    if old or mode == "staged":
        code, out = git(root, "show", f"{'HEAD' if old else ''}:{name}", check=False)
        return out if code == 0 else ""
    try:
        return (root / name).read_text(errors="replace")
    except OSError:
        return ""


def package_names(text):
    try:
        data = json.loads(text) if text else {}
    except json.JSONDecodeError:
        return set()
    names = set()
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        names |= set(data.get(section) or {})
    return names


def check_new_dependencies(root, mode, findings):
    """A package name that does not exist, or is a near-miss of a real one, is a supply-chain risk."""
    new = set()
    changed = {name for name, _, _ in added_lines(root, mode)}
    for name in changed:
        base = Path(name).name
        if base == "package.json":
            before = package_names(content_at(root, name, mode, old=True)) if mode != "initial" else set()
            new |= package_names(content_at(root, name, mode)) - before
    for name, _, line in added_lines(root, mode):
        if fnmatch.fnmatch(Path(name).name, "requirements*.txt"):
            match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._\-]*)", line)
            if match and not line.lstrip().startswith(("#", "-")):
                new.add(match.group(1))
    if new:
        findings.append(("WARN", f"New dependencies: {', '.join(sorted(new))}. Confirm each exists on the "
                                 f"registry under exactly this name and is the package you mean."))


def check_workflows(root, mode, findings):
    changed = {name for name, _, _ in added_lines(root, mode)
               if name.startswith(".github/workflows/") and name.endswith((".yml", ".yaml"))}
    for name in sorted(changed):
        run_indent = None
        for number, line in enumerate(content_at(root, name, mode).splitlines(), 1):
            indent = len(line) - len(line.lstrip())
            start = re.match(r"\s*(?:-\s+)?run:", line)
            if start:
                run_indent = line.index("run:")
            elif run_indent is not None and line.strip() and indent <= run_indent:
                run_indent = None
            if run_indent is not None and ACTIONS_UNTRUSTED.search(line):
                findings.append(("WARN", f"{name}:{number} puts attacker-controlled text into a shell step. "
                                         f"Pass it through `env:` and quote the variable."))
                break


def detect_checks(root, notes):
    """Return a list of (label, command) for the check tools this project has."""
    checks = []
    package = root / "package.json"
    if package.exists():
        runner = "npm run"
        if (root / "pnpm-lock.yaml").exists():
            runner = "pnpm run"
        elif (root / "yarn.lock").exists():
            runner = "yarn"
        elif (root / "bun.lockb").exists() or (root / "bun.lock").exists():
            runner = "bun run"
        try:
            scripts = json.loads(package.read_text()).get("scripts", {})
        except (json.JSONDecodeError, OSError):
            scripts = {}
        for label, names in (("typecheck", ("typecheck", "type-check", "tsc")), ("lint", ("lint",)),
                             ("test", ("test",)), ("build", ("build",))):
            for name in names:
                if name in scripts:
                    checks.append((label, f"{runner} {name}"))
                    break
        if (root / "package-lock.json").exists():
            checks.append(("audit", "npm audit --audit-level=high"))
        elif (root / "pnpm-lock.yaml").exists():
            checks.append(("audit", "pnpm audit --audit-level high"))
        else:
            notes.append("No npm or pnpm lockfile: the dependency audit was not run.")
    pyproject = root / "pyproject.toml"
    if (root / "requirements.txt").exists() or pyproject.exists():
        if shutil.which("pip-audit"):
            checks.append(("audit", "pip-audit"))
        else:
            notes.append("pip-audit is not installed: Python dependencies were not audited.")
    text = pyproject.read_text(errors="replace") if pyproject.exists() else ""
    if "ruff" in text or (root / "ruff.toml").exists():
        checks.append(("lint", "ruff check ."))
    if "mypy" in text or (root / "mypy.ini").exists():
        checks.append(("typecheck", "mypy ."))
    if "pytest" in text or (root / "pytest.ini").exists() or (text and (root / "tests").is_dir()):
        checks.append(("test", "pytest -q"))
    if (root / "go.mod").exists():
        checks += [("vet", "go vet ./..."), ("test", "go test ./...")]
    if (root / "Cargo.toml").exists():
        checks += [("lint", "cargo clippy -- -D warnings"), ("test", "cargo test")]
    return checks


def run_checks(root, checks, findings):
    env = dict(os.environ, CI="1")
    for label, command in checks:
        print(f"  running {command} ...", flush=True)
        argv = shlex.split(command)
        program = shutil.which(argv[0])
        if program is None:
            findings.append(("BLOCK", f"{label} could not run, `{argv[0]}` is not installed: {command}"))
            continue
        try:
            result = subprocess.run([program, *argv[1:]], cwd=root, env=env, capture_output=True,
                                    text=True, errors="replace", timeout=CHECK_TIMEOUT)
        except subprocess.TimeoutExpired:
            findings.append(("BLOCK", f"{label} timed out after {CHECK_TIMEOUT}s: {command}"))
            continue
        if result.returncode == 0:
            findings.append(("PASS", f"{label}: {command}"))
        else:
            tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-15:])
            # A dependency advisory needs a decision, not an automatic stop.
            severity = "WARN" if label == "audit" else "BLOCK"
            findings.append((severity, f"{label} failed: {command}\n{tail}"))


def scan_repository(root, staged, findings):
    if git(root, "rev-parse", "--is-inside-work-tree", check=False)[0] != 0:
        if staged:
            findings.append(("BLOCK", "Not a git repository: there is nothing staged to check."))
            return
        findings.append(("WARN", "Not a git repository, so every file was scanned. Run `git init` so work "
                                 "can be committed and rolled back."))
        scan_secrets(root, "tree", findings)
        return
    has_head = git(root, "rev-parse", "--verify", "-q", "HEAD", check=False)[0] == 0
    mode = "staged" if staged else ("head" if has_head else "initial")
    check_env_files(root, mode, findings)
    scan_secrets(root, mode, findings)
    if has_head:  # on a first commit every dependency is new; listing them all is noise
        check_new_dependencies(root, mode, findings)
    check_workflows(root, mode, findings)
    if not staged:
        check_size(root, mode, findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", nargs="?", default=".", help="project root (default: current directory)")
    parser.add_argument("--run", action="store_true", help="also run the detected check commands")
    parser.add_argument("--staged", action="store_true", help="check only staged changes (pre-commit hook)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    findings = []
    try:
        scan_repository(root, args.staged, findings)
    except (GitError, OSError) as error:
        # Fail closed: a scan that could not run must not look like a clean one.
        findings.append(("BLOCK", f"The scan could not complete, so nothing is known about this change. {error}"))

    if not args.staged:
        notes = []
        checks = detect_checks(root, notes)
        findings += [("WARN" if args.run else "INFO", note) for note in notes]
        if args.run and checks:
            run_checks(root, checks, findings)
        elif checks:
            findings += [("INFO", f"{label}: {command}") for label, command in checks]
            findings.append(("INFO", "These were detected but not run. Rerun with --run."))
        else:
            findings.append(("INFO", "No check commands detected. See CLAUDE.md for how to test this project."))

    order = {"BLOCK": 0, "WARN": 1, "PASS": 2, "INFO": 3}
    for severity, message in sorted(findings, key=lambda item: order[item[0]]):
        if args.staged and severity not in ("BLOCK", "WARN"):
            continue
        print(f"{severity:5}  {message}")

    blocked = sum(1 for severity, _ in findings if severity == "BLOCK")
    if blocked:
        print(f"\nBLOCKED: {blocked} finding(s) must be fixed before committing.")
        return 1
    if not args.staged:
        ran = "Checks passed. " if args.run and any(s == "PASS" for s, _ in findings) else ""
        print(f"\nNo blocking findings. {ran}The secret scan matches known formats only; "
              f"a clean result is not proof that the change is safe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
