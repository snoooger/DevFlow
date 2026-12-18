import express from "express";

export function createApp(db) {
  const app = express();
  app.use(express.json());

  // Every route below requires a valid bearer token.
  app.use((req, res, next) => {
    const header = req.get("authorization") ?? "";
    const token = header.startsWith("Bearer ") ? header.slice(7) : "";
    const user = db.prepare("SELECT id, name FROM users WHERE token = ?").get(token);
    if (!user) return res.status(401).json({ error: "unauthorized" });
    req.user = user;
    next();
  });

  app.get("/notes", (req, res) => {
    const notes = db
      .prepare("SELECT id, title, body, created_at FROM notes WHERE user_id = ? ORDER BY id")
      .all(req.user.id);
    res.json(notes);
  });

  app.post("/notes", (req, res) => {
    const { title, body = "" } = req.body ?? {};
    if (typeof title !== "string" || title.trim() === "") {
      return res.status(400).json({ error: "title is required" });
    }
    const result = db
      .prepare("INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)")
      .run(req.user.id, title.trim(), String(body));
    res.status(201).json({ id: Number(result.lastInsertRowid), title: title.trim(), body: String(body) });
  });

  return app;
}
