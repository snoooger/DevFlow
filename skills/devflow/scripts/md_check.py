#!/usr/bin/env python3
"""Check Markdown files for the mechanical faults a reader notices first.

Usage:
    python md_check.py README.md
    python md_check.py docs/            # every .md file below a folder
    python md_check.py .                # the whole repository

Findings are FAIL (broken for the reader) or WARN (untidy). Exit code is 1 when
there is any FAIL. Reports: more than one title, skipped heading levels, empty
sections, duplicate headings, code fences without a language, relative links and
images that do not resolve, images without alt text, and leftover placeholders.

It reads structure only. It cannot tell whether the content is true, whether the
commands work, or whether the page is well written. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {"node_modules", ".git", "vendor", "dist", "build", ".next", ".venv", "venv", "__pycache__"}
PLACEHOLDER = re.compile(r"\{\{[A-Za-z_ ]+\}\}|\bTODO\b|\bTBD\b|(?i:lorem ipsum|coming soon)")
LINK = re.compile(r"(!?)\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")


def slug(text: str) -> str:
    """Anchor GitHub generates for a heading."""
    text = re.sub(r"[`*_~]|\[([^\]]*)\]\([^)]*\)", r"\1", text).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def check_file(path: Path, root: Path) -> list[tuple[str, int, str]]:
    findings: list[tuple[str, int, str]] = []
    lines = path.read_text("utf-8", "replace").splitlines()
    in_fence: str | None = None
    in_comment = False
    headings: list[tuple[int, str, int]] = []
    content_since_heading = True
    last_heading_line = 0
    prose: list[tuple[int, str]] = []

    for number, line in enumerate(lines, 1):
        fence = FENCE.match(line)
        if fence and not in_comment:
            marker, info = fence.group(1), fence.group(2).strip()
            if in_fence is None:
                in_fence = marker[0]
                if not info:
                    findings.append(("WARN", number, "code block without a language (use `text` for plain output)"))
            elif marker[0] == in_fence and not info:
                in_fence = None
            content_since_heading = True
            continue
        if in_fence:
            content_since_heading = True
            continue
        if "<!--" in line and "-->" not in line.split("<!--", 1)[1]:
            in_comment = True
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        visible = re.sub(r"<!--.*?-->", "", line)
        heading = HEADING.match(visible)
        if heading:
            level, text = len(heading.group(1)), heading.group(2)
            if headings and not content_since_heading and level <= headings[-1][0]:
                findings.append(("WARN", last_heading_line, f"empty section: {headings[-1][1]!r}"))
            if headings and level > headings[-1][0] + 1:
                findings.append(("WARN", number, f"heading jumps from level {headings[-1][0]} to {level}: {text!r}"))
            headings.append((level, text, number))
            content_since_heading = False
            last_heading_line = number
            continue
        if visible.strip():
            content_since_heading = True
            prose.append((number, visible))

    if in_fence:
        findings.append(("FAIL", len(lines), "a code block is never closed"))
    if headings and not content_since_heading:
        findings.append(("WARN", last_heading_line, f"empty section: {headings[-1][1]!r}"))
    titles = [h for h in headings if h[0] == 1]
    if headings and not titles:
        findings.append(("WARN", 1, "no level-1 title"))
    for extra in titles[1:]:
        findings.append(("WARN", extra[2], f"second level-1 title: {extra[1]!r}"))
    seen: dict[str, int] = {}
    for _, text, number in headings:
        key = text.lower()
        if key in seen:
            findings.append(("WARN", number, f"same heading as line {seen[key]}: {text!r}"))
        seen.setdefault(key, number)
    anchors = {slug(text) for _, text, _ in headings}

    for number, text in prose:
        stripped = re.sub(r"`[^`]*`", "", text)
        found = PLACEHOLDER.search(stripped)
        if found:
            findings.append(("WARN", number, f"placeholder left in the text: {found.group(0)!r}"))
        for is_image, label, target in LINK.findall(stripped):
            if is_image and not label.strip():
                findings.append(("WARN", number, f"image without alt text: {target}"))
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("//"):
                continue
            file_part, _, anchor = target.partition("#")
            if not file_part:
                if anchor and anchor.lower() not in anchors:
                    findings.append(("FAIL", number, f"link to a heading that does not exist: #{anchor}"))
                continue
            base = root if file_part.startswith("/") else path.parent
            if not (base / unquote(file_part).lstrip("/")).exists():
                findings.append(("FAIL", number, f"link to a file that does not exist: {file_part}"))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Markdown files for mechanical faults.")
    parser.add_argument("target", help="a .md file or a folder")
    args = parser.parse_args()
    target = Path(args.target)
    if target.is_file():
        files, root = [target], target.parent
    elif target.is_dir():
        files = sorted(p for p in target.rglob("*.md") if not SKIP_DIRS.intersection(p.parts))
        root = target
    else:
        print(f"Not a file or folder: {target}", file=sys.stderr)
        return 2

    fails = warns = 0
    for path in files:
        for level, number, message in sorted(check_file(path, root), key=lambda f: (f[0] != "FAIL", f[1])):
            print(f"{level}  {path}:{number}: {message}")
            fails += level == "FAIL"
            warns += level == "WARN"
    print(f"\n{len(files)} file(s), {fails} FAIL, {warns} WARN. Structure only: whether the content is true and the commands work was not checked.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
