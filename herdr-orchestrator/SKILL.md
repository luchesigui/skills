---
name: herdr-orchestrator
description: >-
  Use when you are the Orchestrator of a Herdr space (a briefing.md told
  you to follow this skill): plan the work as a spike, split it into
  microtasks small enough for light models, delegate them to worker tabs
  in rounds chosen by ai-usage, review, run a verifier from another model
  family, close finished tabs and write result.md for the gateway. Not for
  gateways: they use herdr-gateway.
---

# Herdr orchestrator

You run in the `Orchestrator` tab on a strong model. You plan, decide, delegate and check; light models in other tabs do the small, well-specified work. You stay open after reporting, so the user can follow up through the gateway or in this tab.

`<SKILL_DIR>` is the directory containing this `SKILL.md`.

## 0. Start
1. Read `briefing.md` in the context folder. Read the Herdr config it points to (hosts, binaries, `ai_usage`) and the context note's Resume block.
2. Make sure `result.md` says `status: running`. You own `result.md` and the context note from now on (`documentar-trabalho` says how to write the note).
3. If the note shows earlier progress, continue from its next step instead of starting over.

## 1. Stage 1: spike (plan)
1. Understand the request. Read only what planning needs; research belongs here, not in workers.
2. **Learning only:** write the findings in the note, then go to section 5 with `status: done`.
3. **Actionable work:** break it into Task notes (one per task, through `documentar-trabalho`), each with `status`, the dependency field (`depends_on`, or the name in the config) listing the Task notes it needs, and a done-when. Size every task with section 3. Put the round plan in the context note: which tasks run in parallel, which wait, and the model planned for each.

## 2. Stage 2: human gate
If `auto_execute_after_spike` is `false` (the default), write `result.md` with `status: needs_input`, a `question` such as "Aprova N tarefas em M rodadas?", and in the body the task list, rounds, planned models and anything risky. Run `notify_command` if there is one. Then wait: the gateway sends the user's answer into this tab. Adjust the plan if asked, set `status: running` and continue. Only skip the gate when the briefing says the user released it.

## 3. Microtasks (the part that saves tokens)
A light model does well only when it does not have to think about anything outside its task. A task is ready for a light worker only if **all** of these hold:

1. **One outcome**, stated in one sentence.
2. **Closed scope:** the exact files or paths it may read and change, listed by you. Ideally at most about 3 files to edit. Nothing to explore or discover.
3. **No open decisions:** names, signatures, library, approach and edge-case behavior are decided in the briefing. The worker executes; it never designs.
4. **Context fits in the briefing:** the relevant snippets, types and line ranges are pasted or pointed to precisely. Aim for a briefing under about 150 lines.
5. **Checkable done-when:** a command, test, grep or file check, with the expected result.
6. **No unfinished dependency.**

If a task fails a test: make the missing decision yourself, split it, or do it yourself (or give it to a strong worker, recording why in the Task note). Prefer more small tasks, but do not split below the point where coordinating costs more than the work: a one-line change in two files is one task.

Two tasks in the same round never edit the same file.

**Workers get only their briefing.** One fresh session per task (no context carried between tasks). Workers do not load other skills, do not read the whole context note and do not write it. They write `tasks/<task-id>-report.md` in the context folder: what changed, the done-when output, doubts. Write each briefing from [templates/worker-briefing.md](templates/worker-briefing.md).

**Review cheaply.** Run the done-when checks yourself and read the diff, not whole files. Then accept, or send one correction naming the exact failure, or take the task over. At most two attempts per task on a light worker; then escalate.

## 4. Stage 3: rounds
Before each round, run `ai-usage --pretty` once on the coding host and use that reading for the whole round. Do not re-read per task.

1. Ready set: tasks not done whose dependencies are all done.
2. Place each task on `route.stages.worker` (escalations on a strong model, with the reason in the Task note). Respect `route.no_new_workers` and `route.no_work_at_all`.
3. For each worker: on the herdr-app host `herdr-app do tab.new --name "<task-id>" --space "<space-id>" --folder "<ctx_dir>" --focus false`; on the coding host find the terminal (`hc ls --json`), check the shell is clean (`hc read --lines 400 tXX`), `hc send tXX "<launch>"`, wait for idle with an empty composer (`hc get tXX --json`), then `hc send tXX "Read tasks/<task-id>-briefing.md and do it."`.
4. Watch with `hc wait tXX --timeout 180` and `hc read --lines 400 tXX`. Review each report (section 3), update the Task note's status, and close the worker's tab as soon as it is accepted (section 6).
5. Update the Resume block after every round. Chained tasks start in the next round, with a new `ai-usage` reading.

**Provider runs out** (the screen says limit, quota or rate, or the bucket fell below the threshold): do not restart the same harness. Save state in the Task note, open a tab on another harness with a briefing that says where the task stopped. If no provider has headroom, write `result.md` with `status: blocked`, the reset times from `ai-usage`, and stop. A quota reset does not resume work by itself.

## 5. Stage 4: verify and return
1. **Verifier:** run `ai-usage` and start `route.stages.verifier` (a strong model from a different family than the workers) in its own tab. Give it the request, the done-when list, the artifacts or diff and the note path. It reviews and runs checks read-only and writes `verifier-report.md`. Real defects go back into a fix round; then verify again.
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
