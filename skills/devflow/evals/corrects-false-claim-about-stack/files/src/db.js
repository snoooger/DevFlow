import { DatabaseSync } from "node:sqlite";

export function createDb(path = ":memory:") {
  const db = new DatabaseSync(path);
  db.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY,
      name TEXT NOT NULL,
      token TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS notes (
      id INTEGER PRIMARY KEY,
      user_id INTEGER NOT NULL REFERENCES users(id),
      title TEXT NOT NULL,
      body TEXT NOT NULL DEFAULT '',
      created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
  `);
  return db;
}

export function seed(db) {
  db.prepare("INSERT INTO users (id, name, token) VALUES (?, ?, ?)").run(1, "alice", "token-alice");
  db.prepare("INSERT INTO users (id, name, token) VALUES (?, ?, ?)").run(2, "bob", "token-bob");
  const insert = db.prepare("INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)");
  insert.run(1, "Belanja", "susu, telur, roti");
  insert.run(1, "Ide proyek", "aplikasi pencatat invoice");
  insert.run(2, "Rahasia Bob", "pin brankas 4411");
}
