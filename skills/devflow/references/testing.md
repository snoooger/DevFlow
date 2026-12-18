# Testing: tests that can fail for the right reason

A test earns its place by failing when the behaviour breaks and staying green when the code is merely rearranged. Count nothing else: not the number of tests, not coverage.

## Before writing a test

Name the change to the production code that would make this test fail.

- If you cannot name one, the test checks nothing.
- If the only change that fails it is a deliberate decision (a renamed constant, a reworded message), it is a change detector. Test the behaviour that depends on that decision.

## What to test

- Each acceptance criterion, through the public interface a user or caller uses.
- The edges the requirement names: empty, too large, malformed, duplicate, not allowed, another user's data.
- Every bug fixed, as a regression test that failed before the fix.
- Logic with real branching: money, dates, permissions, state machines, parsing.

Leave out: getters and plain wiring, the framework's own behaviour, and a second test of something already covered at another level.

## Which level

Choose by where the risk is, not by a ratio.

| Risk | Test at |
|---|---|
| A rule or calculation is wrong | The function, directly, with many cases |
| Parts do not fit together: route, validation, database, permissions | The whole request against a real test database |
| A user cannot complete the main flow | One or two end-to-end runs in a browser, for the flows that earn the money |

For a typical web app, most of the value is in the middle row: call the endpoint, check the response and the stored result.

## Mocks

- Replace only what you do not control: third-party APIs, the clock, randomness, the network. Use a real test database where you can.
- Never mock your own modules to make a test easier to write. The test then proves the mock.
- Never assert on the mock in place of the outcome, unless the call itself is the contract (for example "exactly one email is sent").
- A fake response has the full shape of the real one, taken from a recorded response or the types. A hand-trimmed fake drifts from reality and the test passes while production breaks.

## Tests worth nothing

- The expected value is computed by the code under test. Write the expected value by hand.
- It asserts only that nothing was thrown, or that a result is truthy.
- A "rejects bad input" case that is rejected by a different check than the one meant.
- It reads the database or private state where the public interface could show the same thing.
- Production code exported or changed only so a test can reach it.
- It passed the first time it ran, and you never saw it fail.

## See it fail

A new test must be seen failing before it is trusted: run it before the code exists, or break the code on purpose and run it. For a critical rule, try a small mutation (flip a condition, skip a side effect) and confirm some test goes red. If none does, a test is missing.

## Fixing a bug

1. Write the test that reproduces it. See it fail for the reported reason.
2. Fix the cause.
3. See it pass, then run the whole suite.

Prefer strengthening an existing test over adding a near-copy.

## When a test fails

A failing test is evidence of a defect until shown otherwise. Do not delete it, skip it, loosen its assertion or regenerate a snapshot to get green. If the test itself is wrong, say why in the commit that changes it.

## Flaky tests

A test that fails one run in ten is a bug in the test or the code. Fix it now; a suite that is sometimes red stops being read.

- Wait for the condition (poll with a timeout), never for a fixed time.
- Control the clock and the random seed.
- Each test creates the data it needs and does not depend on another test's leftovers or on order.

## Test data

Small, readable, made for the case: the reader should see in the test why the outcome follows. Use builders with sensible defaults and override only what the case is about. Never copy production data into tests.

## Reporting

State the command, the counts (passed, failed, skipped) and when it ran relative to your last edit. A skipped test is reported as skipped, with the reason.
