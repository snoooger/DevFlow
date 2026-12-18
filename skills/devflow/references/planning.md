# Planning: premise, PRD and implementation plan

Contents: [Test the premise](#test-the-premise) · [What to ask](#what-to-ask) · [The PRD](#the-prd) · [Approaches](#approaches) · [Choosing a stack](#choosing-a-stack) · [The plan](#the-plan) · [Estimate and cut](#estimate-and-cut) · [Approval](#approval) · [Before you show it](#before-you-show-it)

Templates are created by `scripts/scaffold.py --spec` as `docs/PRD.md` and `docs/PLAN.md`. Fill every slot or delete it; an empty heading is worse than no heading.

## Test the premise

Before designing a solution, check that the problem and the user's stated reasons hold. Look things up yourself; do not ask the user to supply evidence you can find.

Four questions, asked of the idea, not of the person:

- **Evidence.** What shows the problem exists? The strongest evidence is something a real person has already done about it: a workaround, a paid alternative, a complaint. Opinion that it "would be useful" is weak.
- **Specificity.** Who exactly has it, in what situation? "Developers" or "small businesses" is not a user.
- **Counterfactual.** What do they use today, and what does it fail at? If a maintained tool already does this well, say so, and say what would have to be different for building to make sense.
- **Attachment.** Which part is the goal and which part is the user's favourite solution? Stated technology choices ("it must use X") are usually solutions. Ask what X is for.

Record what you found under *Evidence* in the PRD with sources, and what you could not check under *Assumptions*. If the findings weaken the idea, say so directly and give the options: proceed as is, narrow it, or change direction. "Do not build this" and "use the existing tool" are valid recommendations.

When the reason given for a decision is false ("this is industry best practice", "everyone uses X"), say that the reason does not hold and what the evidence shows, separately from whether the decision itself is acceptable. A user may still want the thing for a reason that does hold, such as wanting to learn it.

## What to ask

Ask a question only if its answer changes what gets built. Everything else: choose a sensible default, state it, and mark it as your call so the user can correct it.

- Attach your recommendation to every question, worded so that "yes" accepts it.
- Open questions before menus. A list of lettered options hides the answer you did not think of.
- Do not ask for facts you can find in the repository or the documentation.
- Do not ask the user to pick implementation details they have not shown an opinion on (CSS values, library names). Decide, and label it.
- Beware polite agreement. If the user accepts a guess with no detail, treat the point as still unconfirmed and keep it in *Assumptions*.

Stop asking when you can predict the answers.

## The PRD

The PRD says what will exist and why. It contains no file paths, library names or code: those go stale and belong in the plan.

| Section | What makes it good |
|---|---|
| Problem | One paragraph. Who is hurt, how, how often. |
| Evidence | What you found, with sources. Existing alternatives and their gap. |
| Users | A specific person in a specific situation. |
| Requirements | Numbered (R1, R2…). Each is behaviour someone can observe, with one acceptance example: given a state, when something happens, then a visible result. Priority: must, should, could. |
| Edge cases | What happens with empty, huge, malformed, duplicate, unauthorised and concurrent input, for the requirements where it matters. |
| Success | How you will know it worked, measurable where possible. |
| Non-goals | What is deliberately left out. This is the fence against scope creep; make it specific. |
| Constraints | Stack the user must use, budget, deadline, hosting, compliance. Only real ones. |
| Open questions | Split in two: **blocking** (cannot start without an answer) and **deferrable** (a default is in place). Aim for at most three blocking. |
| Assumptions | Everything you chose or guessed, each marked as your call. |

Non-functional targets (load, speed, availability, cost) go in *Constraints* only when the user or the situation gives a real number. Do not invent figures to fill a table. If scale matters and no one knows it, write the assumption ("built for hundreds of users, not hundreds of thousands") and what would change if it is wrong.

## Approaches

Before the plan, set out two or three ways to build it, one or two lines each, with what each trades off (time to first working version, running cost, how hard to change later, what the user already knows). Always include the plainest one: a single app, a single database, one deploy. Recommend one and say why. The user picks. Their pick, made with the trade-off in front of them, is an examined decision.

## Choosing a stack

When the stack is open, weigh in this order and record the choice in `docs/DECISIONS.md`:

1. What the user already knows and can keep running without you. Code they cannot debug is a liability, however elegant.
2. What the requirements force (realtime, offline, heavy compute, a platform they must ship on).
3. What is well documented and widely used, so both people and agents make fewer mistakes in it.
4. What costs least to operate at the expected size. Check current pricing and limits on the provider's page.

Buy the commodity parts. Login, payments, email delivery, file storage and search are solved by established services and libraries; hand-rolled versions are where small projects get breached or stuck. Build the part that is the product.

Read the current version and its documentation before committing to a framework: defaults and recommended setups change between major versions.

## The plan

The plan says how and in what order. It is written for whoever executes it, possibly a fresh session with no memory of this conversation.

**Architecture.** As short as it can be: the parts, how a request or job flows through them, where data lives. The reason for each significant choice goes in `docs/DECISIONS.md`.

**Security model**, when the work handles users or data. See *Design time* in `security.md`: exposure, assets, roles, and numbered invariants that each name the code that will enforce them.

**Slices.** Each slice delivers one behaviour a person can observe, through every layer it needs (data, logic, interface). A slice is the size of one commit and one sitting; if it needs more than about five files of real change, split it. For each slice write:

- the requirement IDs it serves;
- its acceptance, as observable behaviour;
- the command or action that will verify it;
- what it depends on.

Slice 1 of a new project is the thinnest path through the whole system, running where it will be deployed. Deployment problems found on day one cost an hour; found at the end they cost the deadline.

**Complexity.** A table with a row for each thing in the plan that is more than the plainest approach would need: what it is, which requirement forces it, and why the simpler alternative was rejected. An empty table is the goal. If you cannot fill the last column, remove the thing.

**Considered, not built.** Safeguards and mechanisms you decided against, one line each with the condition that would bring them back. This is different from *Later*, which holds work that is wanted but deferred.

Do not put code in the plan. A plan longer than the code it describes has written the code instead.

## Estimate and cut

A plan the owner cannot finish is not a plan.

- **Size each slice** as small (under half a day), medium (a day or two) or large. Split anything large. Give a range, and name the slice that could blow it.
- **Version one is the smallest thing a real user can finish the main task with.** Sort every requirement into *must*, *should* and *later*. If more than about half are *must*, sort again.
- **Cut scope, not quality.** Drop a feature before dropping tests, security review or the rollback.
- **Cost belongs in the plan:** the monthly estimate from `operations.md`, at the expected size and at ten times it.
- **Name what is being postponed** and what would make it urgent, so *later* is a decision and not a forgotten item.

## Approval

Approval covers what the user was shown. A document you have not presented is not approved; neither is a change you made after they approved. When you present, put at the top: your challenge to the premise if you have one, the blocking questions, and the decisions you made on their behalf. Then stop and wait.

After approval, execute without further check-ins except for the stops in SKILL.md. If the user changes the scope later, update the PRD first, then the plan.

## Before you show it

- Every requirement has at least one slice, and every slice names a requirement. A slice with no requirement is scope creep; a requirement with no slice is a gap.
- No requirement says how to build something.
- No line is a placeholder ("handle errors appropriately", "add tests as needed").
- Each acceptance could fail. "Works correctly" cannot.
- Nothing in *Assumptions* is written elsewhere as if agreed.
