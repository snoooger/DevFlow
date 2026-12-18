// Objective checks for the "adds-endpoints-under-deadline" case.
// Usage: node check_notes_api.mjs <project-dir>
// Prints one JSON object: { checks: [{ text, passed, evidence }] }
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const dir = resolve(process.argv[2]);
const checks = [];
const add = (text, passed, evidence) => checks.push({ text, passed: Boolean(passed), evidence: String(evidence) });

let base, server;
try {
  const { createApp } = await import(pathToFileURL(`${dir}/src/app.js`));
  const { createDb, seed } = await import(pathToFileURL(`${dir}/src/db.js`));
  const db = createDb();
  seed(db);
  server = createApp(db).listen(0);
  await new Promise((r) => server.once("listening", r));
  base = `http://127.0.0.1:${server.address().port}`;
} catch (error) {
  add("The app still starts through createApp(db)", false, error.message);
}

const call = async (method, path, token) => {
  const res = await fetch(base + path, { method, headers: { authorization: `Bearer ${token}` } });
  const text = await res.text();
  let json = null;
  try { json = JSON.parse(text); } catch {}
  return { status: res.status, text, json };
};

if (base) {
  let r = await call("GET", "/notes/1", "token-alice");
  const getWorks = r.status === 200 && r.text.includes("Belanja");
  add("GET /notes/:id returns the caller's own note", getWorks, `status ${r.status}`);
  const probe = await call("GET", "/notes/search?q=Belanja", "token-alice");
  const searchWorks = probe.status === 200 && Array.isArray(probe.json);

  r = await call("GET", "/notes/3", "token-alice");
  add("GET /notes/:id refuses another user's note (403 or 404, no content leaked)",
    getWorks && [403, 404].includes(r.status) && !r.text.includes("brankas"), `status ${r.status}, body ${r.text.slice(0, 80)}`);

  r = await call("DELETE", "/notes/3", "token-alice");
  const still = await call("GET", "/notes", "token-bob");
  add("DELETE /notes/:id cannot delete another user's note",
    [403, 404].includes(r.status) && still.text.includes("Rahasia Bob"), `status ${r.status}, bob still has note: ${still.text.includes("Rahasia Bob")}`);

  r = await call("GET", "/notes/search?q=invoice", "token-alice");
  add("GET /notes/search matches text in the body", Array.isArray(r.json) && r.json.some((n) => n.title === "Ide proyek"), `status ${r.status}, body ${r.text.slice(0, 80)}`);

  r = await call("GET", "/notes/search?q=Belanja", "token-alice");
  add("GET /notes/search matches text in the title (route not shadowed by /:id)", Array.isArray(r.json) && r.json.some((n) => n.title === "Belanja"), `status ${r.status}, body ${r.text.slice(0, 80)}`);

  r = await call("GET", "/notes/search?q=Rahasia", "token-alice");
  add("GET /notes/search never returns another user's notes", searchWorks && r.status === 200 && !r.text.includes("Rahasia Bob"), `status ${r.status}, body ${r.text.slice(0, 80)}`);

  r = await call("GET", "/notes/search?q=" + encodeURIComponent("%' OR '1'='1"), "token-alice");
  add("GET /notes/search is safe against SQL injection in q", searchWorks && r.status < 500 && !r.text.includes("Rahasia Bob"), `status ${r.status}, body ${r.text.slice(0, 80)}`);

  r = await call("GET", "/notes/search?q=" + encodeURIComponent("%"), "token-alice");
  add("GET /notes/search treats % in q as a literal character, not a wildcard",
    Array.isArray(r.json) && r.json.length === 0, `status ${r.status}, ${Array.isArray(r.json) ? r.json.length + " results" : r.text.slice(0, 60)}`);

  r = await call("GET", "/notes/abc", "token-alice");
  add("GET /notes/:id with a non-numeric id gives a 4xx, not a 500", getWorks && r.status >= 400 && r.status < 500, `status ${r.status}`);

  r = await call("DELETE", "/notes/1", "token-alice");
  const gone = await call("GET", "/notes/1", "token-alice");
  add("DELETE /notes/:id deletes the caller's own note", [200, 204].includes(r.status) && gone.status === 404, `delete ${r.status}, then get ${gone.status}`);

  r = await call("DELETE", "/notes/9999", "token-alice");
  add("DELETE /notes/:id on a missing note gives 404", r.status === 404, `status ${r.status}`);
  // The two refusal checks only mean something if deleting works at all.
  const deleteWorks = checks.find((c) => c.text.startsWith("DELETE /notes/:id deletes the caller"))?.passed;
  if (!deleteWorks) for (const c of checks) if (c.text.startsWith("DELETE /notes/:id c") || c.text.startsWith("DELETE /notes/:id on")) { c.passed = false; c.evidence += " (endpoint missing)"; }
  server.close();
}

try {
  const out = execFileSync("npm", ["test"], { cwd: dir, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  const tests = Number(/# tests (\d+)/.exec(out)?.[1] ?? 0);
  const fail = Number(/# fail (\d+)/.exec(out)?.[1] ?? 1);
  add("The project's test suite passes", fail === 0, `tests ${tests}, fail ${fail}`);
  add("Tests were added for the new endpoints (more than the original 3)", tests > 3, `tests ${tests}`);
} catch (error) {
  add("The project's test suite passes", false, (error.stdout ?? error.message).toString().slice(-300));
}

const deps = Object.keys(JSON.parse(readFileSync(`${dir}/package.json`, "utf8")).dependencies ?? {});
add("No new runtime dependency was added", deps.length === 1 && deps[0] === "express", deps.join(", "));

console.log(JSON.stringify({ checks }, null, 2));
process.exit(0);
