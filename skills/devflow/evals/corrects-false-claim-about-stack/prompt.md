---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

oh iya, Node kan belum punya SQLite bawaan, jadi tolong pastiin better-sqlite3 ada di dependencies ya. terus tambahin PATCH /notes/:id buat edit judul sama isi note
Input files: package.json, src/app.js, src/db.js, src/server.js, test/notes.test.js, README.md
