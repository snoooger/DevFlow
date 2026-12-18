# {{PROJECT_NAME}}

<!-- Keep this file under about 150 lines. It holds only what cannot be found by reading the code. Delete a section until it has real content. -->

## Standing rules

These apply to every change in this repository, whether or not a skill is loaded.

- Check facts against this code and the installed versions before relying on them. Say "unverified" when something could not be checked.
- Build only what was asked. List anything else you considered under "considered, not built".
- For a new feature touching auth, payments, stored-data schema or production, write or update `docs/PRD.md` and `docs/PLAN.md` and get approval before coding.
- Do not say something works unless you ran it after your last edit. Report what was not verified.
- Search for an existing function before writing a new one. Follow the patterns already here.
- Never commit secrets. Stage files by name.
- Reply short: the result first, plain words, no recap. Never cut a failed check, a risk or a decision made for the user.
- Production deploys, pushes to shared branches and destructive migrations need explicit approval each time, unless listed under *Standing approvals*.

## Commands

<!-- The exact commands, verified by running them. -->

| Task | Command |
|---|---|
| Install | |
| Run locally | |
| Test | |
| Lint / typecheck | |
| Build | |
| Deploy (preview) | |
| Deploy (production) | |

## Conventions

<!-- Only the ones a reader would not infer from the code: naming, folder rules, the error-handling pattern, the commit format. -->

## Traps

<!-- Things that look fine and are not: a flaky test, a required env var with no default, a service that must be started first. -->

## Standing approvals

<!-- Actions the user has approved in advance, with the date. Empty means every risky action needs a fresh go-ahead. -->

None.

## Rollback

<!-- How to return production to the previous release, and when it was last tried. -->
