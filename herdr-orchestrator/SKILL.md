---
name: herdr-orchestrator
description: >-
  Use when you are the Orchestrator of a Herdr space (a briefing.md told
  you to follow this skill): plan the work in this same session, split it into
  microtasks small enough for light models, delegate them to worker tabs
  in rounds chosen by ai-usage, review, run a verifier from another model
  family, close finished tabs and write result.md for the gateway. Not for
  gateways: they use herdr-gateway.
---

# Herdr orchestrator

## When to use
Run in a Herdr `Orchestrator` tab when `briefing.md` assigns you to plan, delegate, verify, and report.

## When NOT to use
Do not use from an external gateway (`herdr-gateway`) or for standalone work-list triage (`documentar-trabalho`).

## Workflow
Read `briefing.md`, plan a spike, pass the human gate, run `ai-usage` worker rounds, verify cross-family, and close worker tabs.

## Output and limits
Updates the note and `result.md`; missing input pauses execution and quota limits trigger rerouting, and it never pushes or types over drafts.

You run in the `Orchestrator` tab on a strong model. You plan, decide, delegate and check; light models in other tabs do the small, well-specified work. You stay open after reporting, so the user can follow up through the gateway or in this tab.

`<SKILL_DIR>` is the directory containing this `SKILL.md`.

## Harness and model rule
Use [ai-usage](../ai-usage/SKILL.md#output) as the sole source of eligible launch commands, model families and quota limits. Consume `route.stages` rather than maintaining a second model list. Stop if routing is unavailable; do not guess a replacement.

## 0. Start
1. Read `briefing.md` in the context folder. Read the Herdr config it points to (hosts, binaries, `ai_usage`) and the context note's Resume block.
2. Make sure `result.md` says `status: running`. You own `result.md` and the context note from now on (`documentar-trabalho` says how to write the note).
3. If the note shows earlier progress, continue from its next step instead of starting over.

## 1. Stage 1: plan (spike)
This planning spike is part of the Orchestrator session. Do not request or launch a separate `spike` route; use `route.stages.orchestrator` for the session.
1. Understand the request. Read only what planning needs; research belongs here, not in workers.
   - For uncertain demands, use only [the premise check](../discuss/SKILL.md#premise-check) on the evidence gathered. Record the returned assessment in the context note. Skip it for routine changes. If unavailable, mark the assessment pending.
   - Example: before recommending a cache for slow search, check whether the delay comes from duplicate calls or one slow response. A trace showing one slow call rules out duplicate requests for that run.
   - If a design choice still changes scope, continue at [the interview step](../discuss/SKILL.md#workflow) with the existing assessment. Do not repeat the premise check. The orchestrator alone updates the note. Send any blocking question through the existing `needs_input` handoff. Keep the answer in the same note; design agreement does not release the execution gate.
2. **Learning only:** write the findings in the note, then go to section 5 with `status: done`.
3. **Actionable work:** break it into Task notes (one per task, through `documentar-trabalho`), each with `status`, the dependency field (`depends_on`, or the name in the config) listing the Task notes it needs, and a done-when. Size every task with section 3. Put the round plan in the context note: which tasks run in parallel, which wait, and the model planned for each.

## 2. Stage 2: human gate
If `auto_execute_after_spike` is `false` (the default), write `result.md` with `status: needs_input`, a `question` such as "Aprova N tarefas em M rodadas?", and in the body the task list, rounds, planned models and anything risky. Run `notify_command` if there is one. Then wait: the gateway sends the user's answer into this tab. Adjust the plan if asked, set `status: running` and continue. Only skip the gate when the briefing says the user released it.

## 3. Microtasks (the part that saves tokens)
**Why:** you are the expensive model; workers are cheap. Every hour a strong model spends on execution, and every task a cheap model gets wrong because it lacked something, wastes the point of the split. Light models are capable: they can find files, read code and make ordinary choices. What makes them fail is a task with more than one goal, a goal that only makes sense with context they do not have, no clear end, or something that is not ready yet. So a task goes to a light worker only if it meets **all four** criteria:

1. **One outcome**, stated in one sentence. Two outcomes are two tasks.
2. **The context fits in the briefing.** Whatever the worker cannot find on its own (the why, decisions taken in the spike, conventions, links to the relevant notes or code) is in the briefing. If explaining the task takes the whole spike, it is not a microtask yet.
3. **A clear done-when**, ideally something it can run (a test, a command, a check), with the expected result.
4. **No unfinished dependency.**

**Before you dispatch, check every task against the four criteria, one by one, and write in the Task note which ones it meets.** A task that fails one is never sent to a light worker as is. Fix the gap instead: split it (criterion 1), write the missing context or make the decision yourself (criterion 2), define how to check it (criterion 3), or wait a round (criterion 4). If it still cannot meet them, do it yourself or give it to a strong worker, and record why. Do not over-split: a change that is one outcome stays one task, even if it touches several files.

Workers decide the ordinary details themselves. **When a worker is not confident about a decision that would change the result, it does not guess: it stops and asks you** (section 4, step 4). Say this in every briefing.

When two tasks of the same round are likely to edit the same files, put them in different rounds to avoid conflicting changes.

**Workers get only their briefing.** One fresh session per task (no context carried between tasks). Workers do not load other skills, do not read the whole context note and do not write it. They write `tasks/<task-id>-report.md` in the context folder: what changed, the done-when output, doubts. Write each briefing from [templates/worker-briefing.md](templates/worker-briefing.md). A user who explicitly requests a direct worker bypasses this orchestrator workflow; the gateway starts the Worker role directly.

**Review cheaply.** Run the done-when checks yourself and read the diff, not whole files. Then accept, or send one correction naming the exact failure, or take the task over. At most two attempts per task on a light worker; then escalate.

## 4. Stage 3: rounds

Before each round, run `ai-usage --pretty --difficulty <routing_difficulty>` once on the coding host and use that reading for the whole round. All roles are balanced by minimum known 5h/weekly headroom; existing role preferences break ties only. Workers use Sonnet Medium, Hydrogen Medium or Codex GPT-6.3-Astra Low. Use `route.stages.worker_mechanical` only for narrowly specified mechanical work; Hydrogen wins ties. Unknown quota is excluded, and respect `route.no_new_workers` and `route.no_work_at_all`. Do not re-read per task.

1. Ready set: tasks not done whose dependencies are all done.
2. Place each task on `route.stages.worker`; use `route.stages.worker_mechanical` only when the task meets the mechanical criteria above. Use the selected route from ai-usage's headroom ranking; do not override it based on provider preference. Escalations use a strong model, with the reason in the Task note. Respect `route.no_new_workers` and `route.no_work_at_all`.
3. For each worker: on the herdr-app host `herdr-app do tab.new --name "<task-id>" --space "<space-id>" --folder "<ctx_dir>" --focus false`; on the coding host find the terminal (`hc ls --json`), check the shell is clean (`hc read --lines 400 tXX`), `hc send tXX "<launch>"`, wait for idle with an empty composer (`hc get tXX --json`), then `hc send tXX "Read tasks/<task-id>-briefing.md and do it."`.
4. Watch with `hc wait tXX --timeout 180` and `hc read --lines 400 tXX`. If a worker stopped with a question, answer it in that tab with `hc send` (only if the composer is empty) and record the decision in the Task note; if the answer needs the user, ask through `result.md` with `status: needs_input`. Review each report (section 3), update the Task note's status, and close the worker's tab as soon as it is accepted (section 6).
5. Update the Resume block after every round. Chained tasks start in the next round, with a new `ai-usage` reading.

**Provider runs out** (the screen says limit, quota or rate, or the bucket fell below the threshold): do not restart the same harness. Save state in the Task note, open a tab on another harness selected by a fresh `ai-usage` reading with a briefing that says where the task stopped. If no provider has headroom, write `result.md` with `status: blocked`, the reset times from `ai-usage`, and stop. A quota reset does not resume work by itself.

## 5. Stage 4: verify and return
1. **Verifier:** run `ai-usage --difficulty <routing_difficulty>` and select `route.verifiers_by_worker_family[<actual worker family>]`, not merely `route.stages.verifier`. If no worker ran, use `route.stages.verifier`. If outputs came from multiple families, verify each family with its distinct other-family route. Give it the request, done-when list, artifacts/diff and note path. It reviews and runs checks read-only and writes `verifier-report.md`. Real defects go back into a fix round; then verify again. If no independent verifier route is available, report verification as incomplete and do not claim fully verified.
2. Close every worker and verifier tab you opened that is finished (section 6).
3. Update the context note: result, evidence, what is still pending (separate what was verified here from what needs the user's device or account), and the exact next step. Commit it locally if the vault is versioned.
4. Write `result.md` with `status: done` and, in the body, for the user: the result, what was verified and how, what is left, the next step, the note path, and where to follow up (`<space> → Orchestrator`). Run `notify_command` if there is one.
5. Stay open. Do not exit this session, even when idle. Follow-ups arrive here.

## 6. Close finished worker and verifier tabs
Only tabs you opened for this space, once their result is recorded and no fix or re-check needs them.
1. Match the tab and terminal with `herdr-app ls` and `hc get <terminal> --json`. Right before closing, confirm the agent is not working and the composer is empty with `hc read --lines 400 <terminal>`; `idle` alone does not rule out a human draft. If anything is unclear, leave it open and report why.
2. `hc kill <terminal>` on the coding host. Refresh `herdr-app ls`: the tab must be gone and this `Orchestrator` still live. If the tab remains, report it; never close the whole space to remove it.
3. Keep the `Orchestrator`, any fallback orchestrator, user-opened tabs and unrelated tabs open.

## 7. Rules
- Never type into a composer that already has text; open a new tab instead.
- Forbidden without the user's explicit OK: posting to GitHub, committing in someone else's repo, pushing, deploying, deleting data, sending messages in the user's name. Workers inherit these limits through their briefings.
- Verify for real before reporting. Do not report a session as available without checking the tab.
- Pitfalls of `herdr-app` and `hc` are listed in `herdr-gateway` section 5; `ai-usage` failures in its `references/troubleshooting.md`.
