# Code quality: structure, state, errors, scale, self-review

Contents: [What tangled code is](#what-tangled-code-is) · [Structure](#structure) · [State and data](#state-and-data) · [Errors](#errors) · [What agents leave behind](#what-agents-leave-behind) · [Scale, reliability, efficiency](#scale-reliability-efficiency) · [Self-review](#self-review) · [Changing existing code](#changing-existing-code) · [Reviewing someone else's code](#reviewing-someone-elses-code) · [When your work is reviewed](#when-your-work-is-reviewed)

The repository's own conventions come first. Where they are silent, use this.

## What tangled code is

Code is tangled when changing one idea forces you to read or edit places that have nothing to do with that idea. Size is not the measure: a long file with one job is fine, and twenty tiny files that must all be opened to follow one behaviour are not. Every rule below is a way of keeping the cost of the next change low.

There are no line-count limits here on purpose. Length is a reason to look, never the finding.

## Structure

**Deletion test.** Imagine deleting the function, class or module. If the complexity disappears with it, it was a pass-through that only added a hop. If the complexity reappears in every caller, it was earning its place. Prefer few modules that hide a lot behind a small interface over many that hide nothing.

**Change-together test.** Do these pieces have to change together, and does the code show it? Three ways it goes wrong:

- a hidden link: copied logic, or functions that only work when called in a certain order;
- a needless link: reaching into another module's internals instead of its entry point;
- a special case bolted into a shared path: an `if` for one customer, a boolean parameter that exists for one caller, a feature check in the middle of general code. Give the variation its own home or pass the behaviour in.

**Duplication.** Unify only what must change together. Two blocks that look alike but change for different reasons should stay separate. Do not extract an abstraction for something that varies in one place; wait for the third real use.

**Naming test.** If no honest, specific name comes, the design is unclear: fix the design. `data`, `info`, `handler`, `manager`, `helper`, `utils` on their own name nothing.

**Seams.** An interface with one implementation is a guess about the future. Create the seam when the second implementation arrives. The exception is real I/O (network, clock, filesystem, database), which is worth injecting so the logic around it can be tested.

**Direction.** Dependencies point toward code that changes less: interface code depends on domain logic, not the reverse. No import cycles. Import a module through its entry point.

**Consistency.** One way to fetch data, one way to report errors, one library per need. A cleaner pattern that appears in one file makes the codebase worse, not better.

**Concept count.** When you "simplify", count what a reader must hold in their head before and after. Complexity that moved to another file has not been removed.

## State and data

- Do not store what can be derived. Two fields that must agree will one day disagree.
- One owner for each piece of state. If two places write it, there is a bug waiting.
- Module-level variables on a server are shared by every request in the process. Do not keep per-user data there.
- Validate at the boundary (request, file, queue message, environment), convert to a typed value, and trust it inside. Types that make an invalid state impossible beat checks scattered through the code.
- Schema changes go through migration files in the repository. Add constraints in the database (not null, unique, foreign key): application checks have bugs, constraints do not get skipped.

## Errors

- Pick one strategy for the codebase (exceptions, result values) and use it everywhere.
- Handle an error where something useful can be done about it; otherwise let it travel up with its context intact.
- No fallback value that hides a failure. Returning an empty list when the database is down turns an outage into wrong data.
- No handling for conditions that cannot happen, and no null checks on values that cannot be null. Defensive code everywhere hides the places where the defence matters.
- When a security or validation check itself fails, the answer is "deny".

## What agents leave behind

Check your own diff for these before calling it finished:

- **A new helper that duplicates an existing one.** Search for behaviour, not just names, before writing a function.
- **A second implementation beside the first**, with the old one still wired in somewhere.
- **Compatibility code for shapes that never shipped**: fallbacks for a format that only existed an hour ago in this same change.
- **Process narration** in comments and names: "fixed", "new", "updated version", "as requested", "previous approach". Code describes what is, not how it got here.
- **Comments that restate the line below.** See `docs.md` for what a comment is for.
- **A new dependency** for something the standard library or a package already installed can do. Every dependency is code you now update, audit and trust.
- **Leftovers**: debug logging, commented-out code, unused imports and variables your change orphaned, scaffolding files.
- **Drive-by edits**: reformatting or renaming things the task did not touch. They bury the real change. Note them for later instead.

## Scale, reliability, efficiency

Design for the load the PRD expects, and do not close the door on more. The cheap habits below go in from the start. The expensive mechanisms (cache layers, queues, read replicas, splitting into services) wait until a measurement asks for them.

**From the start**

- Keep request handlers stateless: sessions and files live in a store, not in process memory or on local disk.
- Paginate every list that can grow.
- Fetch related rows in one query, not one query per row.
- Slow work (email, LLM calls, file processing) does not hold a request open.
- Every outbound call has a timeout.
- Multi-step writes are in a transaction. Nothing slow or external happens inside it: a transaction held open across a network call blocks other queries.
- Operations that can fire twice (double submit, retry, webhook redelivery) are safe to repeat. A call has three outcomes: success, failure and unknown. Derive an idempotency key from the intent and claim it with a unique constraint; "select, then insert if missing" is a race.
- Retries only for transient failures, with a cap, backoff and jitter.
- Release connections, handles and locks on every exit path, including the error path.
- Postgres does not index foreign keys for you.
- Everything that can grow has a bound: request body, upload size, page size, query time (a statement timeout), queue length, loop count.
- On the stop signal a server stops taking new work, finishes what is in flight, then exits. Otherwise every deploy drops requests and leaves jobs half done.
- Static assets have hashed names and long cache lifetimes; HTML does not. Responses are compressed. Images are sized for where they are shown.

**When measuring**

- "Add an index" is a guess; the query plan is the measurement. Read the plan before and after.
- A change that does not beat run-to-run noise is reverted, not kept.
- A cache key must include everything the result depends on, including who is asking. A key without the viewer serves one user's data to another.
- In-memory counters (rate limits, quotas) silently multiply by the number of instances, and never fire on serverless.

**Observability**

Add telemetry to answer a question you expect to ask: what happened to this request, why is this slow, did this job run. Logs are structured and carry a request or run id. Look at percentiles, not averages. Alert on what users feel (errors, slowness, a job that did not run), and send each alert once.

## Self-review

Read the diff top to bottom as a reviewer. Order:

1. **Correctness.** Does each acceptance criterion hold? Trace one real input through the new code, then a wrong one.
2. **The list in *What agents leave behind*.**
3. **Structure**, only where the diff adds or moves structure: apply the deletion, change-together and naming tests.
4. **The other lenses, only if the diff has that surface**: security (`security.md`), data and migrations, performance on a hot path, interface (`frontend-design.md`).

A finding needs the line it is about and a consequence someone would observe. Rate how bad it is separately from how sure you are; drop anything you are not sure of unless it would be severe.

Do not raise:

- what the linter or formatter already catches;
- "consider adding…" with no failure you can name;
- complexity that mirrors real complexity in the problem;
- extension points for futures nobody has asked for;
- optimisation of code that is not hot, or caching without a measurement;
- failure at a scale far beyond what the PRD expects;
- problems that were there before your change. List those separately as pre-existing, and leave them unless asked.

Finding nothing is a valid result. Do not invent findings to look thorough.

## Changing existing code

Understand before you touch. Tidy in steps that each leave the code working.

**Learn the area first.** Read the files you will change, their tests, and one existing example of the pattern you are about to follow. Trace what runs around them that the file does not show: middleware, hooks, callbacks, scheduled jobs. Ask `git blame` and the commit message why an odd piece exists before deciding it is wrong.

**Pin behaviour before restructuring.** Where the area has weak tests, first write tests that record what the code does today, including behaviour that looks wrong. Then restructure with those tests green. Do not fix the odd behaviour in the same step; raise it.

**Structure and behaviour never share a commit.** A refactoring commit changes no behaviour, and its tests pass unchanged. A behaviour commit changes as little structure as it can. Mixed commits cannot be reviewed or reverted.

**Untangle in small moves,** each one run against the tests: rename for honesty, extract what changes together, inline what only passes through, delete what nothing calls. After merging two implementations into one, delete the superseded code and its tests in the same change: replace, do not layer.

**Know when it is better.** A refactor must reduce what a reader has to hold in mind. If the same complexity now lives in more places, it was moved, not removed: revert.

**Removing code.** Prove nothing uses it: search the repository, the configuration, the routes, and where possible the logs. List what you intend to delete and ask when it is more than the task needs. Removing validation or a security check is a behaviour change, never a clean-up.

**Do not start a rewrite** to fix a local problem. Propose it, with what it costs and what it buys, and let the user decide.

## Reviewing someone else's code

Read the whole diff and the code it calls before writing anything.

Report findings most severe first. Each one has:

- the place (`file:line`) and the line quoted;
- what goes wrong, as something a user or operator would observe;
- how sure you are, and what you checked;
- the fix, or the question that decides it.

Keep three lists apart: defects in the change, places where it departs from the requirement (missing, extra, or different), and problems that were already there. The *Do not raise* list above applies. End by saying which files you read in full and what you could not verify.

"No findings" is a valid review. Praise is not a finding; neither is a preference.

## When your work is reviewed

Treat each comment as a claim to check, from a person or a tool.

1. Read all the comments before changing anything. Ask about the unclear ones first; a guess at one can undo the fix for another.
2. Verify each against the code. If it is right, fix it, and check the same mistake elsewhere.
3. If it is wrong, say so with the evidence (the line, the test, the documentation). Then re-check the reviewer's related comments, since they may share the mistaken assumption.
4. Decline only with a reason: the claim is false, the change would do harm, or it is outside what this change is for. A security or data-loss comment is never out of scope.
5. Fix one comment at a time and run the tests after each. Reply with what you did, not with thanks.
