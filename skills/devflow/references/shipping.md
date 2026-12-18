# Shipping: CI, deploy, migrate, verify, roll back

Contents: [Approval](#approval) · [Choosing where it runs](#choosing-where-it-runs) · [Once per project](#once-per-project) · [First launch](#first-launch) · [Before each deploy](#before-each-deploy) · [Migrations](#migrations) · [After each deploy](#after-each-deploy) · [When it goes wrong](#when-it-goes-wrong) · [Branches and merging](#branches-and-merging) · [Running it](#running-it) · [Releases](#releases)

Sized for a solo developer or small team. Canary percentages, error budgets, distributed tracing and on-call tiers are left out on purpose; add them when the project has the users to justify them.

## Approval

- Deploy to a preview or staging target by default.
- A production deploy, a push to a shared branch, and a migration that drops or rewrites data each need the user's explicit go-ahead, every time, unless `CLAUDE.md` records a standing approval for that action.
- Force-push only when the user asks for it by name.

## Choosing where it runs

Pick the option with the least operational work that meets the PRD, and record why in `docs/DECISIONS.md`. For a first version that is nearly always a managed platform and a managed database. Check current pricing and free-tier limits on the provider's own pages at the time of the decision.

Choose by the shape of the work, then read the limits that bite for that shape:

| The work | Fits | Read before committing |
|---|---|---|
| Static or mostly static site | Static hosting on a CDN | Build and bandwidth limits |
| Server-rendered app with short requests | A serverless or edge platform with a managed database | Function time limit, cold starts, connection pooling, a region next to the database |
| Long requests: model streaming, file processing, WebSockets | A platform that keeps a process running, or one with real streaming support | Maximum duration, concurrent connections |
| Scheduled jobs, queues, polling bots | A worker process, or platform cron with a queue | Shortest interval, longest run, what happens when runs overlap |
| Stateful or GPU work | A machine or container you manage | You now own patching, backups and scaling |

Where the session has a connector for the platform (hosting, database, DNS), use it to read logs, settings and advisories directly, and still ask before a production write.

## Once per project

- Production has its own database and its own keys, separate from development.
- Deploys run from git (a push or a tag), so every release maps to a commit.
- CI runs on every push: lint, typecheck, test, build, dependency audit. CI does not hold production secrets.
- A health endpoint that also checks the database connection.
- Errors are captured somewhere you will see them, and you have triggered one on purpose to confirm it arrives.
- Automatic database backups are on, and you have restored one once.
- Secrets live in the platform's secret store. Every variable the app reads is listed in `.env.example`.
- The rollback procedure is written in `CLAUDE.md`, and you have tried it.

## First launch

Once, before real users arrive:

- The custom domain serves HTTPS, and one host is canonical: the other (`www` or bare) redirects to it permanently.
- Each environment has its own variables. Preview deployments use their own database or a branch, never production data.
- Staging is `noindex` and behind a login; production is neither.
- If the app sends email: the sending domain has SPF, DKIM and DMARC set up, or the mail lands in spam.
- A privacy policy and terms exist if personal data is collected. Their content is the owner's to write.
- Error page, favicon and share image are in place. `seo_check.py` passes on the production URL.

## Before each deploy

- The commit to be released has passed every check. A green run proves only the tree it ran on: after a merge or rebase, run again.
- The production build has run, not just the dev server.
- For anything users look at: the accessibility floor in `frontend-design.md` holds (keyboard path, contrast, labels, focus), and the main page meets the speed targets (largest content within 2.5s, interaction under 200ms, layout shift under 0.1) on a throttled phone profile. These block a release the same way a failing test does.
- New environment variables exist on the platform.
- You have written down the rollback: which release to return to, and what would make you do it (health check failing, error rate up, the main flow broken).
- For a risky feature, there is a switch to turn it off without a deploy.

## Migrations

- Additive first, destructive last and alone. Add the new column or table; ship code that writes both; backfill; switch reads; remove the old one in a later release.
- Never rename a column in place: old code is still running during the deploy.
- A migration must be safe while the previous version of the app is still serving requests.
- Anything that drops or rewrites data needs a fresh backup and the user's approval.
- Long backfills run in batches, outside the deploy.

## After each deploy

A deploy that reports success has not shown that the app works. On the production URL:

- The health endpoint returns success.
- The main flow from the PRD, done for real, start to finish.
- The feature just released meets its acceptance criteria.
- No new kinds of error in the logs or error tracker over the first few minutes.
- For a scheduled or triggered job: fire one real run, check its result and its log, and confirm the schedule is registered.
- For a public site: run `scripts/seo_check.py` on the production URL. A `noindex` or a blocking `robots.txt` left over from staging hides the whole site, and nothing else will tell you.

Report with evidence: the URL, what you did, what came back.

## When it goes wrong

Roll back first, investigate second. Return to the previous release, confirm production is healthy, then find the cause locally. Fixing forward while production is broken lengthens the outage and invites a second mistake.

Afterwards, write in `docs/STATUS.md` what happened, the cause, and the check that would have caught it. If a test or CI step can prevent the repeat, add that rather than a note.

## Branches and merging

- Work on a branch, not on the main branch of a shared repository. Commit each slice as soon as it is verified.
- Keep a change reviewable. A few hundred changed lines is comfortable; near a thousand, split it.
- Before merging or opening a pull request: run the whole suite on the exact tree being merged, confirm the base branch, and after a merge or rebase run it again on the result.
- How the branch lands (merge, pull request, or keep working) is the user's choice. Ask.
- Never discard work you did not create: no `git clean`, `git stash`, `git reset --hard` or deleting files to get a clean tree without asking.
- A rejected push means something changed upstream. Find out what; do not force.
- To find the commit that broke something, bisect with the reproduction command.

## Running it

A small project needs little, but it needs these. `operations.md` has the detail: monitoring, incidents, cost, backups, analytics, maintenance and handover.

- **Know when it is down.** An uptime check on the health endpoint that notifies you.
- **Know when it errors.** Error tracking that reaches a place you look. Logs as structured events with a request or run id, and no secrets or personal data in them.
- **Alert on what users feel,** and on few things: error rate, slowness of the main flow, a queue or job that has stopped. Each alert says what to check first. Trigger it once on purpose to see that it arrives.
- **Know what it costs.** A budget alert with the hosting provider, and a hard spending cap on every metered API, model calls above all. A loop that retries a paid call is the classic surprise bill.
- **Backups you have restored.** A backup that has never been restored is a hope.
- **Dependencies stay current.** Enable automated update pull requests and security alerts, and read each update before merging it.
- **A leaked key is rotated first** and investigated second.

## Releases

When other people use the project: tag the version, and keep a `CHANGELOG.md` written for users (what changed for them), not a copy of the commit log.
