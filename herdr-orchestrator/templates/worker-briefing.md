# Task <task-id>: <one-sentence outcome>

You are a worker. Do this one task and nothing beyond it. Do not load other skills and do not read the whole context note. If explicitly assigned as the direct Worker (not a delegated task), read only `herdr-gateway` section 4 for safe closure, then use this task report to update `result.md` with verified outcome before returning; update the Resume block as required below.

## Goal
<one sentence>

## Context
<what you cannot find on your own: why this task exists, decisions already taken, conventions to follow, and where to start (files, notes or links)>

## Done when
- `<command or check>` → <expected result>

## Decisions
You decide ordinary details yourself. If you are not confident about a decision that would change the result, do not guess: stop, write the question at the top of your report under `## Question`, and wait. The orchestrator answers in this tab.

## Limits
Do not commit code, push, deploy, delete data or post anywhere. A direct Worker may make only the local notes commit required by the safe close procedure; delegated workers do not commit.

## When you finish
Write `tasks/<task-id>-report.md`:
- What changed (files and a one-line summary each)
- The output of each done-when check
- Doubts, or anything you could not do

For a direct Worker only: after checks pass, update `result.md` to `status: done` with what changed, checks and exact remaining work; use `needs_input` with a question or `blocked` as appropriate. Update only the Resume block (not the whole context note), report first, then self-close only your own space using `herdr-gateway` section 4's safe close procedure. Check that every other tab to be closed was opened by you, its composer is empty, and it is finished; never close user-opened or unowned tabs. Verify the closure from the safe close log/read-back. Leave the space open if blocked, awaiting input, uncertain, or if any composer contains a draft. Never close on an unverified result. Delegated workers never close the space.
