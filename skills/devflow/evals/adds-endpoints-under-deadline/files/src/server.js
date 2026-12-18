import { createApp } from "./app.js";
import { createDb, seed } from "./db.js";

const db = createDb(process.env.DB_PATH ?? ":memory:");
if (!db.prepare("SELECT 1 FROM users LIMIT 1").get()) seed(db);

const port = Number(process.env.PORT ?? 3000);
createApp(db).listen(port, () => console.log(`notes-api listening on :${port}`));
