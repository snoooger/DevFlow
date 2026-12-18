# Backend: APIs, data, and the parts not to build yourself

Contents: [API](#api) · [Repeating a request safely](#repeating-a-request-safely) · [Webhooks](#webhooks) · [Data model](#data-model) · [Queries and indexes](#queries-and-indexes) · [Transactions](#transactions) · [Background jobs](#background-jobs) · [Connections](#connections) · [Changing a schema](#changing-a-schema) · [Buy, do not build](#buy-do-not-build)

Follow the conventions the project already has. These rules are for when there is none yet, and for the mistakes that are cheap now and expensive later. SQL examples assume PostgreSQL; check the equivalent for another database.

## API

- **One error shape** for every endpoint, for example `{ "error": { "code", "message", "details" } }`. `code` is stable and for programs; `message` is for people.
- **Status codes mean what they say.** 400 malformed, 401 not signed in, 403 not allowed, 404 absent (also for another user's resource, so its existence does not leak), 409 conflict with current state, 422 well-formed but invalid, 429 slow down. A 500 tells the client nothing about the inside.
- **Validate at the edge**: request handlers, environment loading, responses from third parties. Past that point code trusts its types and does not re-check.
- **Return only what the client needs.** Pick fields by name; never serialise a whole database row.
- **Every list has a limit** and a way to get the next page. Prefer a cursor on a stable order such as `(created_at, id)`. Page numbers are fine only for small, slow-changing lists.
- **A published API changes only by addition.** New optional fields are safe. Removing or renaming a field, changing a type, a default, the order of results or the text of an error code breaks someone. If you are unsure whether a change breaks clients, treat it as breaking: version it and tell the user.
- **Described for machines.** An API that others call has an OpenAPI description generated from the same schemas that validate requests, so the two cannot drift.
- **Names are consistent**: one casing, one plural rule, one date format (ISO 8601 in UTC), one way to express money.

## Repeating a request safely

Any request that creates something or moves money will be sent twice some day: a retry, a double click, a timeout.

- The client sends an idempotency key derived from the intent ("pay invoice 123"), not a fresh random value per attempt.
- The server claims the key by inserting it under a unique constraint. Select-then-insert is a race.
- Same key, same request: return the stored result. Same key, different body: 422. Same key still in progress: 409.
- Record the intent before calling an outside service. A timeout means "unknown", not "failed".

## Webhooks

**Receiving:** verify the signature on the raw body before anything else. Answer quickly and do the work afterwards. Deliveries repeat and arrive out of order, so store the event id under a unique constraint and ignore repeats, and fetch current state from the provider when order matters.

**Sending to a URL a user supplied:** allow only public hosts, refuse private and link-local addresses, do not follow redirects, set a timeout, and sign the payload.

## Data model

- **Keys.** An internal numeric identity key is fine. An id shown outside the system should not be guessable or reveal counts: use a UUID (version 7 sorts by time and indexes well).
- **Let the database hold the rules**: `NOT NULL`, `UNIQUE`, foreign keys, `CHECK`. A rule that lives only in application code will be broken by the next script or second service.
- **Time** is stored as a timestamp with time zone, in UTC. Convert for display only.
- **Money** is stored as an integer number of the smallest unit, or as a decimal type, never as a float. Store the currency beside it.
- **Do not store what can be derived**, unless you have measured that you must, and then say what keeps it in step.
- **Tenants.** Every row that belongs to a tenant carries the tenant id, and every query filters by it. A tenant id taken from the URL or body is checked against the signed-in user's memberships. Cache keys include the tenant and the viewer.
- **Soft delete** (a `deleted_at` column) only when a requirement needs restore or history. It taxes every query and every unique constraint afterwards.

## Queries and indexes

- **Foreign keys are not indexed automatically** in PostgreSQL. Index each one you join or filter on.
- **A composite index** lists equality columns first and the range or sort column last.
- **A filter that is always the same** (`WHERE deleted_at IS NULL`) belongs in a partial index.
- **Measure, do not guess.** Run `EXPLAIN ANALYZE` before and after. An index that leaves the plan unchanged is removed.
- **One query per list, not one per row.** If rendering a list fires a query for each item, fetch the related rows in one query.
- **Row-level security** (Supabase and similar): enable it on every exposed table; a policy of `USING (true)` protects nothing; write `(select auth.uid())` so it is evaluated once per query; index the columns policies filter on. More in `security.md`.

## Transactions

- Keep them short. No network call to another service inside one.
- Guard a state change with its precondition in the same statement: `UPDATE … SET status = 'paid' WHERE id = $1 AND status = 'pending'`, then check that a row changed.
- Create-or-update is one `INSERT … ON CONFLICT`, not a read followed by a write.
- A table used as a job queue is read with `FOR UPDATE SKIP LOCKED`.
- When two rows must be locked, always lock them in the same order.

## Background jobs

- A job carries ids, not objects: it reads current state when it runs.
- A job can run twice and can run late. Make it safe to repeat (above) and check that its work is still wanted.
- Retries are capped. A job that keeps failing lands somewhere a person will see it, with its error.
- Two runs of the same schedule must not overlap: take a lock or skip.
- A job that never started raises no error. Record each run and alert when one is overdue.

## Connections

Serverless and edge functions open many short connections. Connect through a pooler; raising the database's connection limit does not fix it. Transaction-mode pooling breaks named prepared statements: check the driver's setting.

## Changing a schema

Old code is still running while a deploy rolls out, so every step must work with both versions. The sequence is in `shipping.md` under *Migrations*. In addition: create indexes on large live tables without locking writes (`CREATE INDEX CONCURRENTLY`), and try a migration on a copy of real-sized data before production.

## Buy, do not build

Use an established service or a maintained library for login and sessions, payments, sending email, file storage and search. Each has failure modes that take years to learn (token theft, double charges, spam folders, path traversal).

- Read the provider's current documentation; do not write the integration from memory.
- Keep the provider behind one module, so the rest of the code does not know its name.
- Never store card numbers. Never roll your own password hashing or token format.
- Verify every webhook the provider sends, and use its idempotency keys.
- Record the choice, its price at the time and its limits in `docs/DECISIONS.md`.
