# AI features and automation

Contents: [Choose the simplest tier](#choose-the-simplest-tier) · [Write the contract first](#write-the-contract-first) · [Model calls](#model-calls) · [Cost and latency](#cost-and-latency) · [Retrieval](#retrieval) · [Tools and agents](#tools-and-agents) · [Untrusted input](#untrusted-input) · [Evals](#evals) · [Running unattended](#running-unattended) · [Visual workflow tools](#visual-workflow-tools) · [Verify](#verify)

Two things make this code different from ordinary features: its output is not deterministic, and it runs when nobody is watching. "I tried it once and it worked" is evidence for neither.

Model names, prices, limits and SDK calls change faster than memory. Read the provider's current documentation before writing any of them. Never guess an SDK signature.

## Choose the simplest tier

1. **Plain code.** If rules can do it, there is no model call.
2. **One model call** with structured output, inside ordinary code.
3. **A fixed workflow**: several calls in an order your code decides.
4. **An agent**: the model decides the next step in a loop.

Move up only when the tier below cannot do the job. An agent is justified when the task is too varied to script, valuable enough to pay for, and its mistakes can be caught and undone. Most reliable systems are mostly deterministic code with model steps at the few points that need judgment. Context the task is known to need is fetched by your code, not left for the model to go and ask for.

## Write the contract first

In the plan, before code:

- **Trigger**: request, schedule, webhook, incoming message.
- **Input**: its shape, where it comes from, and which parts come from outside and cannot be trusted.
- **Output**: its exact shape and where it goes.
- **Side effects**: everything changed in the outside world (messages sent, rows written, money moved, posts made).
- **Failure**: what state things are left in if step 3 of 5 fails.

## Model calls

- Prompts are code: in their own files or named constants, under version control, reviewable as diffs.
- Model id and parameters live in configuration, in one place.
- When code consumes the result, request structured output and validate it against a schema. On invalid output, retry once with the validation error, then fail visibly.
- Do not silently truncate input to fit a limit. Decide what to do when it is too long (summarise, chunk, refuse) and make that explicit.
- Set an output-token cap, a timeout and a per-run cost estimate; multiply by expected volume and record it in `docs/DECISIONS.md`.
- Send the context that matters, not everything available.

## Cost and latency

- Use the smallest model that passes the eval. Route easy cases to a cheap model and send only the hard ones up.
- Put the part of the prompt that never changes first, and use the provider's prompt caching for it where offered.
- Work that nobody is waiting for goes through the provider's batch interface where offered.
- Stream output to a person who is waiting. Never stream into code that needs the whole result.
- Record tokens, cost and duration for every call, with the run id. Without that there is no way to find what got expensive.

## Retrieval

When answers must come from the user's own documents:

- Start with the simplest search that could work (keyword or the database's full-text search). Add embeddings when the eval shows it missing things that are worded differently.
- Split documents on their own structure (headings, sections), and keep the title and source with every piece.
- Evaluate retrieval separately from the answer: for each test question, is the right passage among the results? A wrong answer from the right passage is a prompt problem; a missing passage is a search problem.
- Access rules are applied in the search query, per user. Filtering after retrieval leaks.
- Answers cite the passages they used, and say so when nothing relevant was found instead of answering from general knowledge.
- Re-index when documents change, and record which version of a document an answer came from.

## Tools and agents

- The model chooses what to do; your code controls how it is done. Permissions, limits and validation are enforced in code. The system prompt is not a security boundary.
- Few tools, each with a description that says **when** to call it, typed parameters, bounded results (a limit, and a signal that more exists), and errors that tell the model what to try next.
- Cap the loop: a maximum number of steps and a token budget per task. After about three consecutive failures of the same tool, stop and hand over to a person.
- Irreversible actions (sending to people, deleting, paying) wait for human approval. The pause sits between the model choosing the tool and your code running it, so the run's state must be saved and resumable.
- Start with a dry-run mode that logs what would have happened.

## Untrusted input

Text from outside (emails, web pages, uploaded documents, user messages, tool results) may contain instructions aimed at the model. Treat it as data.

- Keep it visibly separate from your instructions in the prompt, and know that separation alone does not stop injection.
- A model that reads untrusted text does not get tools that can cause harm, unless code checks each call.
- Model output never becomes a shell command, a query, a URL to fetch or HTML without validation.
- Verify the signature of every webhook before processing it.

The full list is under *LLM applications* in `security.md`.

## Evals

Build the eval before tuning the prompt, or fixing one case will quietly break another.

- One eval per flow. Inputs come from real logs and bug reports before anything synthetic. Include hard cases and cases that should be refused. Fifteen is a floor; small sets are noisy, so repeat runs and do not read meaning into a difference of a few points.
- Grade with code where possible (exact match, schema, contains, a computed check). Use a model as judge only for what code cannot assess, with a written rubric.
- The runner calls the application's real entry point, not a copy of the prompt.
- Sanity-check the eval itself: a run with known-correct answers should score near the top, and a run with empty answers near the bottom. "No answer" is not the same as "answered no".
- Grade an agent on the end state it produced, not on the path it took.
- Separate infrastructure failures (timeouts, rate limits) from wrong answers when counting.
- Keep the eval set and its results in the repository under `evals/`.

## Running unattended

- **Safe to repeat.** A run has three outcomes: succeeded, failed, unknown. Check or claim a "done" marker with a unique key before each side effect, so a retry does not double it.
- **Retries** for rate limits (429), server errors (5xx) and network failures, with backoff, jitter and a cap. Other client errors are not retried.
- **A timeout on every outbound call.**
- **A record of every run**: id, start time, trigger, short input summary, result, duration, cost, error. No secrets or raw personal data in it.
- **Failure reaches a person**, in a place they look.
- **Missed runs are detected.** A failure alert never fires for a job that did not start. Record a heartbeat and alert when it is late.
- **Respect rate limits** of the services you call; batch and pause.
- **Scrapers** honour `robots.txt` and terms of service, pause between requests, and fail loudly when the page structure changes.

## Visual workflow tools

For n8n and similar tools the same rules hold; these are the places they get skipped.

- Export each workflow to JSON and commit it, so there is history and a way back. Secrets stay in the tool's credential store and are never typed into a node's fields or an expression.
- Every workflow has an error path: an error workflow or branch that reports the failed run, with its id, where a person will see it.
- Turn on retries only for nodes that are safe to repeat, and make the ones with side effects safe first (*Safe to repeat* above).
- A webhook trigger verifies its caller (signature or secret header) in the first node. The test URL and the production URL are different: check which one the sender has.
- Logic that outgrows a few nodes moves to a code step or a small service with tests. A canvas with fifty nodes is spaghetti that cannot be reviewed.
- Pin sample data while building, then run once with real input before switching the workflow on.

## Verify

- Run with realistic input: empty, very long, another language, malformed.
- Run the eval and report the score with the number of cases and repeats.
- Break it on purpose: wrong API key, one dependency down. It should fail with a clear message and no half-done effects.
- Run it twice with the same input and confirm nothing was doubled.
- Report the measured cost and duration of one run.
