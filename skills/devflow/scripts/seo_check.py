#!/usr/bin/env python3
"""Check what a crawler that does not run scripts can read from a page.

Usage:
    python seo_check.py https://example.com/            # one live URL, plus robots.txt and sitemap
    python seo_check.py dist/                           # every .html file in a built folder
    python seo_check.py index.html                      # one file
Options:
    --max-pages N     limit for folders (default 25)
    --allow-noindex   treat a noindex page as intended

Findings are FAIL (will hurt or hide the page), WARN (should be fixed or confirmed)
and INFO. Exit code is 1 when there is any FAIL.

It reads markup only. It does not judge content, intent, ranking, Core Web Vitals,
or anything that appears only after scripts run. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

USER_AGENT = "devflow-seo-check/1.0"
MAX_BYTES = 5_000_000
TIMEOUT = 20

# Names change: these are the documented ones as of December 2026.
AI_CRAWLERS = {
    "training": ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot"],
    "search index": ["OAI-SearchBot", "Claude-SearchBot", "PerplexityBot"],
    "fetch for a user": ["ChatGPT-User", "Claude-User", "Perplexity-User"],
}
SKIP_TEXT_IN = {"script", "style", "template", "svg", "head"}
SKIP_DIRS = {"node_modules", ".git", ".next", ".astro", ".cache"}


class Page(HTMLParser):
    """Collects the parts of a document that search and AI crawlers read."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang: str | None = None
        self.title = ""
        self.metas: dict[str, list[str]] = {}
        self.canonicals: list[str] = []
        self.hreflang: dict[str, str] = {}
        self.headings: list[tuple[int, str]] = []
        self.images = 0
        self.images_without_alt = 0
        self.links = 0
        self.dead_links = 0
        self.jsonld: list[str] = []
        self.scripts = 0
        self.words = 0
        self._stack: list[str] = []
        self._capture: str | None = None
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang") or None
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.metas.setdefault(key, []).append(a.get("content", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(a.get("href", ""))
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang[a["hreflang"]] = a.get("href", "")
        elif tag == "img":
            self.images += 1
            if "alt" not in a:
                self.images_without_alt += 1
        elif tag == "a":
            self.links += 1
            href = a.get("href", "").strip()
            if not href or href == "#" or href.lower().startswith("javascript:"):
                self.dead_links += 1
        elif tag == "script":
            self.scripts += 1
            if a.get("type", "").lower() == "application/ld+json":
                self._start_capture("jsonld")
        if self._capture and tag in ("br", "div", "p", "li"):
            self._buffer.append(" ")
        if tag == "title" and "svg" not in self._stack:
            self._start_capture("title")
        if re.fullmatch(r"h[1-6]", tag):
            self._start_capture(tag)
        if tag not in ("meta", "link", "img", "br", "hr", "input", "source", "track", "wbr", "area", "base", "col", "embed"):
            self._stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if self._capture and (tag == self._capture or (self._capture == "jsonld" and tag == "script")):
            text = "".join(self._buffer)
            if self._capture == "title":
                self.title = " ".join(text.split())
            elif self._capture == "jsonld":
                self.jsonld.append(text)
            else:
                self.headings.append((int(self._capture[1]), " ".join(text.split())))
            self._capture = None
            self._buffer = []
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data: str) -> None:
        if self._capture:
            self._buffer.append(data)
        if not SKIP_TEXT_IN.intersection(self._stack):
            self.words += len(data.split())

    def _start_capture(self, what: str) -> None:
        if self._capture is None:
            self._capture = what
            self._buffer = []

    def meta(self, key: str) -> str:
        values = self.metas.get(key, [])
        return values[0].strip() if values else ""


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def add(self, level: str, where: str, message: str) -> None:
        self.items.append((level, where, message))

    def count(self, level: str) -> int:
        return sum(1 for item in self.items if item[0] == level)


def fetch(url: str) -> tuple[int, str, dict[str, str], bytes]:
    """Return (status, final URL, headers, body). Status 0 means the request failed."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            headers = {k.lower(): v for k, v in response.headers.items()}
            return response.status, response.geturl(), headers, response.read(MAX_BYTES)
    except urllib.error.HTTPError as error:
        return error.code, url, {k.lower(): v for k, v in error.headers.items()}, b""
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return 0, url, {"error": str(error)}, b""


def jsonld_types(node: object) -> list[str]:
    found: list[str] = []
    if isinstance(node, dict):
        kind = node.get("@type")
        if isinstance(kind, str):
            found.append(kind)
        elif isinstance(kind, list):
            found.extend(str(k) for k in kind)
        for value in node.values():
            found.extend(jsonld_types(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(jsonld_types(value))
    return found


def check_page(html: str, where: str, report: Report, *, url: str | None, robots_header: str, allow_noindex: bool) -> Page:
    page = Page()
    page.feed(html)

    if not page.title:
        report.add("FAIL", where, "no <title>")
    elif not 10 <= len(page.title) <= 65:
        report.add("WARN", where, f"title is {len(page.title)} characters (aim for 10 to 65): {page.title[:70]!r}")

    description = page.meta("description")
    if not description:
        report.add("WARN", where, "no meta description")
    elif not 50 <= len(description) <= 170:
        report.add("WARN", where, f"meta description is {len(description)} characters (aim for 50 to 170)")

    if not page.lang:
        report.add("WARN", where, "<html> has no lang attribute")
    if not page.meta("viewport"):
        report.add("FAIL", where, "no viewport meta tag: the page is not mobile-friendly")

    if not page.canonicals:
        report.add("WARN", where, "no rel=canonical")
    elif len(page.canonicals) > 1:
        report.add("FAIL", where, f"{len(page.canonicals)} canonical links: crawlers will ignore them all")
    elif not urlsplit(page.canonicals[0]).scheme:
        report.add("WARN", where, f"canonical is not an absolute URL: {page.canonicals[0]!r}")

    h1 = [text for level, text in page.headings if level == 1]
    if not h1:
        report.add("FAIL", where, "no <h1>")
    elif len(h1) > 1:
        report.add("WARN", where, f"{len(h1)} <h1> elements: keep one that names the page")
    elif not h1[0]:
        report.add("WARN", where, "<h1> has no text (an image or canvas alone is not readable)")

    if page.images_without_alt:
        report.add("WARN", where, f"{page.images_without_alt} of {page.images} images have no alt attribute (use alt=\"\" for decoration)")

    missing = [tag for tag in ("og:title", "og:description", "og:image", "og:url") if not page.meta(tag)]
    if missing:
        report.add("WARN", where, "missing sharing tags: " + ", ".join(missing))
    elif not urlsplit(page.meta("og:image")).scheme:
        report.add("WARN", where, "og:image is not an absolute URL")
    if not page.meta("twitter:card"):
        report.add("INFO", where, "no twitter:card tag")

    types: list[str] = []
    for block in page.jsonld:
        try:
            types.extend(jsonld_types(json.loads(block)))
        except json.JSONDecodeError as error:
            report.add("FAIL", where, f"a JSON-LD block does not parse: {error.msg} at line {error.lineno}")
    if not page.jsonld:
        report.add("WARN", where, "no JSON-LD structured data")
    if {"AggregateRating", "Review"}.intersection(types):
        report.add("INFO", where, "rating or review markup found: it must match real reviews shown on the page")

    robots = ",".join(page.metas.get("robots", []) + page.metas.get("googlebot", []) + [robots_header]).lower()
    if "noindex" in robots and not allow_noindex:
        report.add("FAIL", where, "noindex: this page will not appear in search (pass --allow-noindex if intended)")
    if "nosnippet" in robots or re.search(r"max-snippet\s*:\s*0\b", robots):
        report.add("WARN", where, "snippets are disabled: the page is also left out of AI answers on Google")

    if page.words < 20 and page.scripts:
        report.add("FAIL", where, f"only {page.words} words of text in the raw HTML: the page is empty to crawlers that do not run scripts")
    elif page.words < 120:
        report.add("WARN", where, f"only {page.words} words of text in the raw HTML: crawlers that do not run scripts see just this")

    if page.dead_links:
        report.add("WARN", where, f"{page.dead_links} of {page.links} links have no real destination (missing href, '#', or javascript:)")

    if page.hreflang:
        if "x-default" not in page.hreflang:
            report.add("WARN", where, "hreflang links without x-default")
        if url and url.rstrip("/") not in {urljoin(url, href).rstrip("/") for href in page.hreflang.values()}:
            report.add("WARN", where, "hreflang links do not include this page itself")

    summary = f"title {len(page.title)} chars · h1 {h1[0][:50]!r} · {page.words} words" if h1 else f"title {len(page.title)} chars · {page.words} words"
    if types:
        summary += " · JSON-LD: " + ", ".join(sorted(set(types))[:8])
    if page.hreflang:
        summary += " · hreflang: " + ", ".join(sorted(page.hreflang)[:10])
    report.add("INFO", where, summary)
    return page


def check_robots(text: str, origin: str, report: Report) -> list[str]:
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(text.splitlines())
    home = origin + "/"
    for agent in ("*", "Googlebot", "Bingbot"):
        if not parser.can_fetch(agent, home):
            report.add("FAIL", "robots.txt", f"blocks {agent} from the home page")
    for group, agents in AI_CRAWLERS.items():
        blocked = [agent for agent in agents if not parser.can_fetch(agent, home)]
        if blocked:
            level = "INFO" if group == "training" else "WARN"
            note = "an owner's choice" if group == "training" else "the site cannot be cited or opened by these assistants"
            report.add(level, "robots.txt", f"blocks AI crawlers ({group}): {', '.join(blocked)}: {note}")
    sitemaps = parser.site_maps() or []
    if not sitemaps:
        report.add("WARN", "robots.txt", "does not name a sitemap")
    return sitemaps


def check_sitemap(body: bytes, where: str, page_url: str | None, report: Report) -> None:
    """Read <loc> entries with a pattern, not an XML parser: a sitemap is untrusted input."""
    text = body.decode("utf-8", "replace")
    if not re.search(r"<(urlset|sitemapindex)\b", text):
        report.add("FAIL", where, "is not a sitemap: no <urlset> or <sitemapindex> element")
        return
    locations = [loc.strip() for loc in re.findall(r"<loc>\s*([^<\s][^<]*)</loc>", text)]
    kind = "sitemap index" if "<sitemapindex" in text else "sitemap"
    report.add("INFO", where, f"{kind} with {len(locations)} entries")
    if not locations:
        report.add("WARN", where, "has no entries")
    elif kind == "sitemap" and page_url and page_url.rstrip("/") not in {loc.rstrip("/") for loc in locations}:
        report.add("INFO", where, "does not list the checked URL")


def check_url(url: str, report: Report, allow_noindex: bool) -> None:
    status, final, headers, body = fetch(url)
    if status == 0:
        report.add("FAIL", url, f"could not be fetched: {headers.get('error', 'unknown error')}")
        return
    if status != 200:
        report.add("FAIL", url, f"answers with status {status}")
        return
    if final.rstrip("/") != url.rstrip("/"):
        report.add("INFO", url, f"redirects to {final}")
    if urlsplit(final).scheme != "https":
        report.add("WARN", url, "is not served over HTTPS")
    check_page(body.decode("utf-8", "replace"), final, report, url=final, robots_header=headers.get("x-robots-tag", ""), allow_noindex=allow_noindex)

    parts = urlsplit(final)
    origin = f"{parts.scheme}://{parts.netloc}"
    robots_status, _, _, robots_body = fetch(origin + "/robots.txt")
    sitemaps: list[str] = []
    if robots_status == 200:
        sitemaps = check_robots(robots_body.decode("utf-8", "replace"), origin, report)
    else:
        report.add("WARN", "robots.txt", f"not found (status {robots_status})")
    sitemap_url = next((s for s in sitemaps if urlsplit(s).netloc == parts.netloc), origin + "/sitemap.xml")
    sitemap_status, _, _, sitemap_body = fetch(sitemap_url)
    if sitemap_status == 200:
        check_sitemap(sitemap_body, sitemap_url, final, report)
    else:
        report.add("WARN", sitemap_url, f"sitemap not found (status {sitemap_status})")


def check_folder(folder: Path, report: Report, max_pages: int, allow_noindex: bool) -> None:
    files = sorted(p for p in folder.rglob("*.html") if not SKIP_DIRS.intersection(p.parts))
    if not files:
        report.add("FAIL", str(folder), "no .html files found: is this the built output?")
        return
    if len(files) > max_pages:
        report.add("INFO", str(folder), f"{len(files)} pages found, checking the first {max_pages} (raise with --max-pages)")
    seen_titles: dict[str, str] = {}
    seen_descriptions: dict[str, str] = {}
    for path in files[:max_pages]:
        where = str(path.relative_to(folder))
        page = check_page(path.read_text("utf-8", "replace"), where, report, url=None, robots_header="", allow_noindex=allow_noindex)
        for value, seen, label in ((page.title, seen_titles, "title"), (page.meta("description"), seen_descriptions, "meta description")):
            if value and value in seen:
                report.add("WARN", where, f"same {label} as {seen[value]}")
            elif value:
                seen[value] = where
    robots = folder / "robots.txt"
    if robots.is_file():
        check_robots(robots.read_text("utf-8", "replace"), "https://example.invalid", report)
    else:
        report.add("WARN", "robots.txt", "not in the folder (fine if the host or framework serves it)")
    sitemaps = sorted(folder.glob("sitemap*.xml"))
    if sitemaps:
        check_sitemap(sitemaps[0].read_bytes(), sitemaps[0].name, None, report)
    else:
        report.add("WARN", "sitemap.xml", "not in the folder (fine if the host or framework serves it)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check what a crawler without scripts can read from a page.")
    parser.add_argument("target", help="URL, folder of built HTML, or one .html file")
    parser.add_argument("--max-pages", type=int, default=25)
    parser.add_argument("--allow-noindex", action="store_true")
    args = parser.parse_args()

    report = Report()
    target = args.target
    if re.match(r"https?://", target):
        check_url(target, report, args.allow_noindex)
    else:
        path = Path(target)
        if path.is_dir():
            check_folder(path, report, args.max_pages, args.allow_noindex)
        elif path.is_file():
            check_page(path.read_text("utf-8", "replace"), path.name, report, url=None, robots_header="", allow_noindex=args.allow_noindex)
        else:
            print(f"Not a URL, folder or file: {target}", file=sys.stderr)
            return 2

    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for level, where, message in sorted(report.items, key=lambda item: order[item[0]]):
        print(f"{level}  {where}: {message}")
    fails, warns = report.count("FAIL"), report.count("WARN")
    print(f"\n{fails} FAIL, {warns} WARN. Read from raw HTML only: content quality, ranking, Core Web Vitals and anything drawn by scripts were not checked.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
