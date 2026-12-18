# Operations: keeping it running after launch

Contents: [What to set up, by size](#what-to-set-up-by-size) · [Monitoring](#monitoring) · [When production breaks](#when-production-breaks) · [Cost](#cost) · [Data safety](#data-safety) · [Product analytics](#product-analytics) · [Maintenance](#maintenance) · [Handover](#handover)

A one-person team has no on-call rota and no ops department. The system has to tell its owner when something is wrong, cost what was expected, and be picked up again after six months away. Set this up as part of the first deploy, not after the first outage.

## What to set up, by size

Do the least that covers the risk. Each row adds to the one above.

| The project | Set up |
|---|---|
| A demo or portfolio piece | Uptime check; platform logs; spending cap |
| Real users | Error tracking; backups restored once; one alert on the main flow; a runbook; product analytics for the main action |
| Paying users or data people depend on | Alerts on error rate and latency; a status note for users; restore drill on a schedule; cost reviewed monthly |

## Monitoring

Three questions, each with one cheap answer:

- **Is it up?** An outside uptime check on a health endpoint that touches the database, notifying a channel the owner reads on a phone.
- **Is it failing?** Error tracking with the release version attached, so a new error points at a deploy.
- **Is it slow?** The platform's request timings for the main flow, at the 95th percentile, not the average.

Rules:

- Logs are structured events with a request or run id. No secrets, tokens or personal data in them.
- Alert on what users feel, on few things: the main flow failing, error rate up, a queue or scheduled job that has stopped. An alert nobody acts on gets deleted.
- Every alert names the first thing to check. Trigger each one once on purpose to see that it arrives.
- A job that never ran raises no error. Record each run and alert when one is overdue.

## When production breaks

In this order:

1. **Stop the harm.** Roll back to the last good release, or switch the feature off. Do not debug forward on production while users are affected.
2. **Say so.** One line to users where they will see it, if they are affected for more than a few minutes.
3. **Find the cause** on a copy, from the evidence: the error, the deploy that preceded it, the logs for one failing request.
4. **Fix, with a test** that fails without the fix.
5. **Write it down** in five lines in `docs/DECISIONS.md` or an incident note: what happened, how it was noticed, the cause, the fix, and the one change that would have caught it earlier. No blame; the point is the fifth line.

Before launch, write `docs/RUNBOOK.md`: how to deploy, how to roll back, where logs and dashboards are, how to restore the database, who holds which account. One page. Test the rollback once.

## Cost

Estimate before choosing the architecture, and check after.

- **Before.** In the plan, a small table: each paid service, its free limit, the unit price, and the monthly cost at the expected size and at ten times it. Read prices from the provider's page on the day; they change.
- **Watch for** costs that grow with use rather than with users: egress, function invocations, build minutes, logs, per-seat tools, metered APIs.
- **Cap it.** A budget alert on every account and a hard limit on every metered API. A retry loop around a paid call is the classic surprise bill.
- **After.** Compare the first real invoice with the estimate, and note the difference in the status file.
- Prefer the option that can be left for a month without a bill surprise over the one that is cheapest at zero traffic.

## Data safety

- **Backups** are automatic, kept somewhere other than the database's own host, and kept for long enough to notice a slow corruption (weeks, not days).
- **A backup counts once it has been restored.** Restore into a scratch database, run the app against it, and write down how long it took. Repeat after any change to the schema tooling or the host.
- **Schema changes without downtime** go in steps: add the new thing, write to both, backfill, switch reads, remove the old thing in a later release. Each step can be rolled back on its own. `shipping.md` has the migration rules.
- **Destructive operations** (dropping, truncating, bulk update or delete) run on a copy first, inside a transaction where the database allows, with the row count checked before commit, and only with the user's approval.
- **Production data stays in production.** Development uses seed data or a scrubbed copy.

## Product analytics

Shipping is not the end of the question "did it work".

- For each feature, name **one event** that means it was used, and decide what number would count as success before launch.
- Start with privacy-light, cookieless page analytics plus a handful of named events. No session recording or third-party trackers without the owner asking for them.
- Events are named for what the user did (`invoice_sent`), carry no personal data, and are listed in one file.
- Look at the funnel for the main flow: visit, start, finish. The step with the biggest drop is the next thing to fix.
- A feature nobody uses after a fair trial is a candidate for removal. Less code is the goal.

## Maintenance

- Automated pull requests for dependency updates and security alerts, grouped weekly. Read the changelog of anything major before merging.
- Pin the runtime version and the lockfile. Note the end-of-support date of the runtime and the framework in the status file.
- A scheduled check, monthly for a live product: restore drill, cost against estimate, error list triaged, expired domains and certificates.
- Remove what is not used: flags that are fully rolled out, dead endpoints, unused dependencies.

## Handover

The test: could someone, or the owner in six months, run and change this with only the repository?

- `README.md`: what it is and how to run it from nothing.
- `docs/RUNBOOK.md`: deploy, rollback, restore, where things are.
- `docs/DECISIONS.md`: the few choices that would be expensive to reverse, and why.
- `docs/STATUS.md`: what is done, what is half-done, what is known broken.
- `.env.example`: every variable, with where to get each value.
- Accounts and domains are owned by the owner, not by whoever set them up.
