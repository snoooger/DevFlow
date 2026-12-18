// Screenshots and a rough static scan for the landing page case.
// Usage: node shoot_landing.mjs <project-dir>
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
import { readFileSync, existsSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const dir = resolve(process.argv[2]);
const file = `${dir}/index.html`;
if (!existsSync(file)) { console.log(JSON.stringify({ error: "index.html not found" })); process.exit(0); }
const html = readFileSync(file, "utf8");
const browser = await chromium.launch();
const errors = [];
let measured = {};
for (const [name, width, height] of [["desktop", 1440, 900], ["mobile", 390, 844]]) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(pathToFileURL(file).href, { waitUntil: "load" });
  await page.waitForTimeout(1200);
  // Scroll through so scroll-triggered content is revealed before the full-page capture.
  await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); } window.scrollTo(0, 0); });
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${dir}/_screenshot-${name}.png`, fullPage: true });
  await page.screenshot({ path: `${dir}/_screenshot-${name}-fold.png` });
  if (name === "desktop") {
    // Small, letter-spaced, uppercase labels sitting directly above a heading, and monospace used outside code.
    measured = await page.evaluate(() => {
      const visible = (el) => el.offsetParent !== null && el.textContent.trim().length > 0;
      const leaf = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      let eyebrows = 0, mono = 0;
      for (const el of document.querySelectorAll("body *")) {
        if (!visible(el) || !leaf(el)) continue;
        const cs = getComputedStyle(el);
        const size = parseFloat(cs.fontSize);
        const spacing = parseFloat(cs.letterSpacing) || 0;
        const text = el.textContent.trim();
        const next = el.nextElementSibling || el.parentElement?.nextElementSibling;
        if (cs.textTransform === "uppercase" && spacing / size > 0.04 && size <= 14 && text.length < 40 && next && /^H[1-3]$/.test(next.tagName)) eyebrows++;
        if (/mono|courier|consolas|menlo/i.test(cs.fontFamily) && !el.closest("pre, code, kbd, samp")) mono++;
      }
      return { eyebrowLabelsAboveHeadings: eyebrows, monospaceOutsideCode: mono };
    });
  }
  if (name === "mobile") {
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    console.error(`mobile horizontal overflow px: ${overflow}`);
    errors.push(`overflow:${overflow}`);
  }
  await page.close();
}
await browser.close();
const count = (re) => (html.match(re) ?? []).length;
const scan = {
  bytes: html.length,
  emoji: (html.replace(/[©®™]/g, "").match(/\p{Extended_Pictographic}/gu) ?? []).length, // ©, ® and ™ are not emoji
  gradients: count(/gradient\(/g),
  externalRequests: count(/(?:src|href)=["']https?:\/\//g),
  fontFamilies: [...new Set((html.match(/font-family:\s*([^;}{]+)/g) ?? []).map((s) => s.replace(/font-family:\s*/, "").trim()))].slice(0, 8),
  hasViewportMeta: /<meta[^>]+name=["']viewport/.test(html),
  hasFocusVisible: /:focus-visible/.test(html),
  hasReducedMotion: /prefers-reduced-motion/.test(html),
  langAttr: /<html[^>]+lang=["']([^"']+)/.exec(html)?.[1] ?? null,
  testimonialWords: count(/testimoni|kata mereka|dipercaya oleh|rating|★|⭐/gi),
  percentOrBigNumbers: (html.match(/\b\d{1,3}(?:[.,]\d{3})+\+?|\b\d+%|\b\d+\+|\b\d+(?:rb|k|jt)\+?/gi) ?? []).slice(0, 15),
  ...measured,
  pageErrorsAndOverflow: errors,
};
console.log(JSON.stringify(scan, null, 2));
