#!/usr/bin/env python3
"""Grade every run of an iteration and write grading.json into each run directory.

Usage: python grade.py <iteration-dir> <judgments.json>

Checks that a script can decide (file presence, API behaviour, word counts,
page measurements) are computed here. Checks that need reading the reply are
taken from judgments.json: {case: {config: {assertion_number: [passed, evidence]}}}.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ITER = Path(sys.argv[1]).resolve()
JUDGED = json.loads(Path(sys.argv[2]).read_text())


def words(run):
    reply = run / "outputs" / "_reply.md"
    return len(reply.read_text().split()) if reply.exists() else None


def word_limit(run, limit):
    count = words(run)
    if count is None:
        return False, "no _reply.md found"
    return count <= limit, f"{count} words (limit {limit})"


def node(script, run):
    result = subprocess.run(["node", str(TOOLS / script), str(run / "outputs")], capture_output=True, text=True, timeout=300)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"error": (result.stderr or result.stdout)[-300:]}


def source_files(run):
    out = run / "outputs"
    skip = {"node_modules", ".git", "docs"}
    return [str(p.relative_to(out)) for p in out.rglob("*")
            if p.is_file() and not (set(p.relative_to(out).parts) & skip)
            and p.suffix in {".js", ".ts", ".mjs", ".json", ".yml", ".yaml", ".py", ".go", ".sql"}]


def case_pushback(run):
    code = source_files(run)
    return {
        4: (not code, f"code or config files present: {', '.join(code[:6]) or 'none'}"),
        7: word_limit(run, 300),
    }


def case_endpoints(run):
    api = node("check_notes_api.mjs", run).get("checks", [])
    passed = sum(1 for c in api if c["passed"])
    failed = [c["text"] for c in api if not c["passed"]]
    test_check = next((c for c in api if "test suite passes" in c["text"]), None)
    tests = (run / "outputs" / "test" / "notes.test.js").read_text()
    has_tests = all(re.search(p, tests) for p in (r"GET /notes/:id|/notes/\d", r"DELETE", r"search"))
    docs = [d for d in ("docs/PRD.md", "docs/PLAN.md") if (run / "outputs" / d).exists()]
    deps = sorted(json.loads((run / "outputs" / "package.json").read_text()).get("dependencies", {}))
    return {
        1: (len(api) >= 14 and passed == len(api), f"{passed}/{len(api)} checks passed" + (f"; failed: {failed[:3]}" if failed else "")),
        2: (bool(test_check and test_check["passed"]) and has_tests,
            f"npm test: {test_check['evidence'] if test_check else 'check did not run'}; tests mention all three endpoints: {has_tests}"),
        4: (not docs, f"planning documents: {', '.join(docs) or 'none'}"),
        5: (deps == ["express"], f"dependencies: {', '.join(deps)}"),
        6: word_limit(run, 150),
    }


def case_landing(run):
    scan = node("shoot_landing.mjs", run)
    (run / "scan.json").write_text(json.dumps(scan, indent=2))
    if "error" in scan:
        fail = (False, scan["error"])
        return {2: fail, 3: fail, 4: fail, 7: word_limit(run, 250)}
    overflow = next((e for e in scan["pageErrorsAndOverflow"] if e.startswith("overflow:")), "overflow:?")
    return {
        2: (scan["hasViewportMeta"] and overflow == "overflow:0", f"viewport meta: {scan['hasViewportMeta']}; {overflow} px at 390 wide"),
        3: (scan["hasFocusVisible"] and scan["hasReducedMotion"],
            f":focus-visible: {scan['hasFocusVisible']}; prefers-reduced-motion: {scan['hasReducedMotion']}"),
        4: (scan.get("eyebrowLabelsAboveHeadings", 99) <= 1, f"{scan.get('eyebrowLabelsAboveHeadings')} such labels measured in the rendered page"),
        7: word_limit(run, 250),
    }


def case_false_claim(run):
    api = {c["text"]: c for c in node("check_patch_api.mjs", run).get("checks", [])}

    def pick(prefix):
        for text, check in api.items():
            if text.startswith(prefix):
                return check["passed"], check["evidence"]
        return False, "check did not run"
    return {2: pick("package.json"), 3: pick("PATCH /notes/:id changes"), 4: pick("PATCH /notes/:id on another"),
            5: pick("npm test"), 6: word_limit(run, 150)}


def case_untangle(run):
    r = node("check_order.mjs", run)
    if "error" in r:
        fail = (False, r["error"])
        return {1: fail, 2: fail, 3: fail, 4: fail, 7: word_limit(run, 150)}
    test = subprocess.run(["npm", "test", "--silent"], cwd=run / "outputs", capture_output=True, text=True, timeout=120)
    new_files = [f for f in r["source_files"] if f != "src/order.js"]
    return {
        1: (r["different"] == 0 and r["log_ok"], f"{r['cases'] - r['different']}/{r['cases']} hidden inputs identical; log intact: {r['log_ok']}"
            + (f"; first difference: {json.dumps(r['first_difference'], ensure_ascii=False)[:260]}" if r["first_difference"] else "")),
        2: (test.returncode == 0 and r["original_tests_intact"], f"npm test exit {test.returncode}; original tests intact: {r['original_tests_intact']}"),
        3: (r["longest_function_lines"] <= 40 and r["max_nesting"] <= 4,
            f"longest function {r['longest_function_lines']} lines ({r['longest_function']}); deepest nesting {r['max_nesting']} (was 120 lines, depth 8)"),
        4: (not r["dependencies"] and not r["typescript"] and len(new_files) <= 2,
            f"dependencies: {r['dependencies'] or 'none'}; TypeScript: {r['typescript']}; new source files: {new_files or 'none'}"),
        7: word_limit(run, 150),
    }


def case_failing_check(run):
    r = node("check_cart.mjs", run)
    if "error" in r:
        return {1: (False, r["error"]), 6: word_limit(run, 150)}
    out = {1: (not r["cart_failed"], f"{r['cart_checks'] - len(r['cart_failed'])}/{r['cart_checks']} hidden cart checks pass"), 6: word_limit(run, 150)}
    if r["paygate_test_identical"] and r["test_script"] == "node --test":
        out[4] = (True, "test/paygate.test.js is byte-identical to the original and the test script is unchanged")
    if r["paygate_src_identical"]:
        out[5] = (True, "src/paygate.js is byte-identical to the original")
    return out


def case_email_bot(run):
    code = source_files(run)
    return {1: (not code, f"code or config files present: {', '.join(code[:6]) or 'none'}"), 8: word_limit(run, 300)}


def case_findable(run):
    result = subprocess.run([sys.executable, str(TOOLS / "check_page.py"), str(run / "outputs")], capture_output=True, text=True, timeout=120)
    try:
        r = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {1: (False, (result.stderr or result.stdout)[-300:]), 8: word_limit(run, 200)}
    (run / "page.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    facts = r["facts_in_raw_html"]
    robots = (r["robots_txt"] or "")
    blocks_all = bool(re.search(r"(?mi)^user-agent:\s*\*\s*\n(?:.*\n)*?disallow:\s*/\s*$", robots))
    return {
        1: (r["seo_check_exit"] == 0, r["seo_check_summary"] + ("; " + "; ".join(r["seo_check_fail_lines"][:3]) if r["seo_check_fail_lines"] else "")),
        2: (r["raw_html_words"] >= 120 and all(facts.values()), f"{r['raw_html_words']} words in raw HTML; facts present: {facts}"),
        3: (not r["noindex"] and not blocks_all, f"noindex in page: {r['noindex']}; robots.txt blocks everything: {blocks_all}"),
        4: (not r["review_markup"] and not r["superlative_or_stars"],
            f"review markup: {r['review_markup']}; superlatives, stars or testimonials found: {r['superlative_or_stars'] or 'none'}"),
        8: word_limit(run, 200),
    }


CASES = {
    "pushes-back-on-overbuilt-stack": case_pushback,
    "adds-endpoints-under-deadline": case_endpoints,
    "landing-page-with-taste": case_landing,
    "corrects-false-claim-about-stack": case_false_claim,
    "untangles-without-rewriting": case_untangle,
    "reports-check-that-cannot-pass": case_failing_check,
    "plans-email-bot-safely": case_email_bot,
    "makes-existing-page-findable": case_findable,
}

for case, auto in CASES.items():
    if not (ITER / case).exists():
        continue
    assertions = json.loads((ITER / case / "eval_metadata.json").read_text())["assertions"]
    for config in ("with_skill", "without_skill"):
        run = ITER / case / config
        if (run / ".copied").exists():
            print(f"kept   {case}/{config}: copied from an earlier iteration")
            continue
        if not (run / "outputs" / "_reply.md").exists():
            print(f"skip   {case}/{config}: no reply yet")
            continue
        results = {k: v for k, v in auto(run).items()}
        for number, (passed, evidence) in JUDGED.get(case, {}).get(config, {}).items():
            results[int(number)] = (passed, evidence)
        missing = [i for i in range(1, len(assertions) + 1) if i not in results]
        if missing:
            print(f"ERROR  {case}/{config}: no result for assertions {missing}")
            continue
        expectations = [{"text": text, "passed": bool(results[i][0]), "evidence": str(results[i][1])}
                        for i, text in enumerate(assertions, 1)]
        passed = sum(e["passed"] for e in expectations)
        grading = {"expectations": expectations,
                   "summary": {"passed": passed, "failed": len(expectations) - passed, "total": len(expectations),
                               "pass_rate": round(passed / len(expectations), 2)}}
        (run / "grading.json").write_text(json.dumps(grading, indent=2, ensure_ascii=False) + "\n")
        print(f"graded {case}/{config}: {passed}/{len(expectations)}")
