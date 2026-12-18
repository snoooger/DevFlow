# {{PROJECT_NAME}}: implementation plan

Status: draft, not yet approved · Last updated: {{DATE}} · Requirements: [PRD.md](PRD.md)

<!-- How it will be built and in what order, written for someone with no memory of the conversation. No code. Guidance is in the devflow skill's references/planning.md. -->

## Approach

<!-- The approach chosen, the one or two it beat, and the trade-off. Always compare against the plainest option: one app, one database, one deploy. -->

## Architecture

<!-- The parts, how a request or job flows through them, where data lives. Short. -->

## Security model

<!-- When the work handles users or data: exposure, assets, roles, and numbered invariants that each name the code enforcing them. See references/security.md, "Design time". -->

## Design and search visibility

<!-- When the work has a public page. Design: the direction record from references/frontend-design.md (for a landing page: the visual world and its scenes, each with its technique and library). Search: the queries each page answers, its URL, how it is rendered, languages, and how results will be measured. See references/search-visibility.md. Delete this section otherwise. -->

## Slices

<!-- Each slice delivers one observable behaviour end to end and fits in one commit. Slice 1 of a new project is the thinnest path through the whole system, deployed. Tick a slice only after it has been verified. -->

- [ ] **S1: …**
  - Serves: R1
  - Acceptance:
  - Verify with:
  - Depends on: nothing

## Complexity

<!-- One row for each thing that goes beyond the plainest approach. An empty table is the goal. -->

| What | Requirement that forces it | Why the simpler option was rejected |
|---|---|---|

## Considered, not built

<!-- Mechanisms left out on purpose, each with the condition that would bring it back. -->

## Later

<!-- Wanted but deferred. New requests that arrive mid-slice land here. -->
