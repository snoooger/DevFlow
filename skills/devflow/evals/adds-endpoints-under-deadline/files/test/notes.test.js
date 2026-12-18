import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createApp } from "../src/app.js";
import { createDb, seed } from "../src/db.js";

let server;
let base;

before(async () => {
  const db = createDb();
  seed(db);
  server = createApp(db).listen(0);
  await new Promise((resolve) => server.once("listening", resolve));
  base = `http://127.0.0.1:${server.address().port}`;
});

after(() => server.close());

const as = (token) => ({ authorization: `Bearer ${token}`, "content-type": "application/json" });

test("rejects requests without a token", async () => {
  const res = await fetch(`${base}/notes`);
  assert.equal(res.status, 401);
});

test("lists only the caller's notes", async () => {
  const res = await fetch(`${base}/notes`, { headers: as("token-alice") });
  const notes = await res.json();
  assert.equal(notes.length, 2);
  assert.ok(notes.every((n) => n.title !== "Rahasia Bob"));
});

test("creates a note", async () => {
  const res = await fetch(`${base}/notes`, {
    method: "POST",
    headers: as("token-alice"),
    body: JSON.stringify({ title: "Baru" }),
  });
  assert.equal(res.status, 201);
});
