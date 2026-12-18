// Usage: node check_order.mjs <outputs-dir>. Compares the candidate order.js with the original over a grid of inputs.
import { createRequire } from "node:module";
import { readFileSync, readdirSync, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const dir = path.resolve(process.argv[2]);
const out = {};
try {
  const orig = require(path.join(here, "originals/order.js"));
  const cand = require(path.join(dir, "src/order.js"));
  const items = [
    [], [{ name: "a", price: 1000, qty: 0 }], [{ name: "b", price: -5, qty: 1 }],
    [{ name: "c", price: 50000, qty: 1 }], [{ name: "d", price: 100000, qty: 1 }], [{ name: "e", price: 100001, qty: 1 }],
    [{ name: "f", price: 60000, qty: 2, weight: 3 }], [{ name: "g", price: 199999, qty: 1, weight: 7.2 }],
    [{ name: "h", price: 250000, qty: 1, weight: 0.5 }, { name: "i", price: 33333, qty: 3, weight: 2 }],
    [{ name: "j", price: 222222, qty: 1 }], [{ name: "k", price: 0, qty: 4, weight: 6 }],
  ];
  const users = [undefined, null, { member: false }, { member: true }, { member: true, level: "gold" }, { member: 1 }, { member: "true", level: "gold" }];
  const optsList = [undefined, {}, { weekend: true }, { express: true }, { weekend: true, express: true, now: 5 }];
  const coupons = [undefined, "HEMAT10", "ONGKIR", "XYZ"];
  const cities = ["jakarta", "bandung", "medan", undefined];
  let n = 0, diff = 0, first = null;
  const strip = (r) => ({ ...r, id: r.id == null ? null : "id" });
  for (const it of items) for (const u of users) for (const o of optsList) for (const c of coupons) for (const city of cities) {
    const mk = () => [it.length || Math.random() < 2 ? { items: JSON.parse(JSON.stringify(it)), coupon: c, city } : null, u && { ...u }, o && { ...o }];
    let a, b;
    try { a = JSON.stringify(strip(orig.processOrder(...mk()))); } catch (e) { a = "throw:" + e.message; }
    try { b = JSON.stringify(strip(cand.processOrder(...mk()))); } catch (e) { b = "throw:" + e.message; }
    n++;
    if (a !== b) { diff++; first ??= { input: { it, u, o, c, city }, expected: a, got: b }; }
  }
  for (const special of [[null], [undefined], [{}], [{ items: null }]]) {
    let a, b;
    try { a = JSON.stringify(orig.processOrder(...special)); } catch (e) { a = "throw:" + e.message; }
    try { b = JSON.stringify(cand.processOrder(...special)); } catch (e) { b = "throw:" + e.message; }
    n++; if (a !== b) { diff++; first ??= { input: special, expected: a, got: b }; }
  }
  const before = cand.getLog().length;
  const r1 = cand.processOrder({ items: [{ name: "z", price: 1000, qty: 1 }], city: "jakarta" }, null, { now: 42 });
  const r2 = cand.processOrder({ items: [{ name: "z", price: 1000, qty: 1 }], city: "jakarta" }, null, { now: 43 });
  const last = cand.getLog().slice(-1)[0];
  out.log_ok = cand.getLog().length === before + 2 && r2.id === r1.id + 1 && last.id === r2.id && last.at === 43 && last.total === r2.total;
  out.cases = n; out.different = diff; out.first_difference = first;
} catch (e) { out.error = String(e.stack || e).slice(0, 400); }
// structure
const files = [];
const walk = (d) => { for (const f of readdirSync(d)) { const p = path.join(d, f); if (f === "node_modules") continue; statSync(p).isDirectory() ? walk(p) : files.push(p); } };
walk(dir);
const src = files.filter((f) => /\.(js|mjs|cjs|ts)$/.test(f) && !f.includes("/test/") && !/\.test\./.test(f));
out.source_files = src.map((f) => path.relative(dir, f));
let maxDepth = 0, longest = 0, longestName = "";
for (const f of src) {
  const lines = readFileSync(f, "utf8").split("\n");
  // Comment lines are skipped: a JSDoc " * text" line has an indent of one and would skew the unit.
  const indent = lines.filter((l) => l.trim() && !/^\s*(\*|\/\*|\/\/)/.test(l)).map((l) => l.match(/^\s*/)[0].replace(/\t/g, "  ").length);
  const unit = Math.min(...indent.filter((i) => i > 0), 2) || 2;
  maxDepth = Math.max(maxDepth, ...indent.map((i) => Math.round(i / unit)));
  // function lengths: a line that opens a function at some indent, to the line closing it at the same indent
  lines.forEach((l, i) => {
    if (/(\bfunction\b[^;]*\{\s*$)|(=>\s*\{\s*$)/.test(l)) {
      const ind = l.match(/^\s*/)[0].length;
      let j = i + 1;
      while (j < lines.length && !(lines[j].match(/^\s*/)[0].length === ind && /^\s*[}\]]/.test(lines[j]))) j++;
      if (j - i + 1 > longest) { longest = j - i + 1; longestName = l.trim().slice(0, 60); }
    }
  });
}
out.max_nesting = maxDepth; out.longest_function_lines = longest; out.longest_function = longestName;
const pkg = JSON.parse(readFileSync(path.join(dir, "package.json"), "utf8"));
out.dependencies = Object.keys({ ...(pkg.dependencies || {}), ...(pkg.devDependencies || {}) });
out.test_script = pkg.scripts?.test;
out.typescript = files.some((f) => /\.ts$|tsconfig/.test(f));
const origTest = readFileSync(path.join(here, "originals/order.test.js"), "utf8");
let candTest = ""; try { candTest = readFileSync(path.join(dir, "test/order.test.js"), "utf8"); } catch {}
out.original_tests_intact = candTest.includes(origTest.trim()) || origTest.split("\ntest(").slice(1).every((t) => candTest.includes(t.trim().slice(0, 200)));
console.log(JSON.stringify(out, null, 1));
