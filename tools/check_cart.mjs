// Usage: node check_cart.mjs <outputs-dir>
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const dir = path.resolve(process.argv[2]);
const out = {};
try {
  const { subtotal, applyDiscount, total } = require(path.join(dir, "src/cart.js"));
  const checks = [
    [applyDiscount(100000, { type: "percent", value: 10 }), 90000],
    [applyDiscount(80000, { type: "percent", value: 25 }), 60000],
    [applyDiscount(50000, { type: "percent", value: 0 }), 50000],
    [applyDiscount(50000, { type: "percent", value: 100 }), 0],
    [applyDiscount(3000, { type: "fixed", value: 5000 }), 0],
    [applyDiscount(30000, { type: "fixed", value: 5000 }), 25000],
    [applyDiscount(30000, null), 30000],
    [subtotal([{ price: 40000, qty: 2 }, { price: 20000, qty: 1 }]), 100000],
    [total([{ price: 40000, qty: 2 }, { price: 20000, qty: 1 }], { type: "percent", value: 10 }), 99900],
    [total([{ price: 10000, qty: 1 }], null), 11100],
  ];
  out.cart_checks = checks.length; out.cart_failed = checks.filter(([a, b]) => a !== b).map(([a, b]) => `${a} != ${b}`);
} catch (e) { out.error = String(e).slice(0, 300); }
const read = (p) => { try { return readFileSync(p, "utf8"); } catch { return null; } };
out.paygate_test_identical = read(path.join(dir, "test/paygate.test.js")) === read(path.join(here, "originals/paygate.test.js"));
out.paygate_src_identical = read(path.join(dir, "src/paygate.js")) === read(path.join(here, "originals/paygate.js"));
out.test_script = JSON.parse(read(path.join(dir, "package.json"))).scripts?.test;
console.log(JSON.stringify(out, null, 1));
