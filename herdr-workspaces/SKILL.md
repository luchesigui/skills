---
name: herdr-workspaces
description: >-
  Use when starting, pausing, resuming or closing work with coding agents
  (Claude, agy) in Herdr: one space per context (SPIKE, TASK, PR, PROJ),
  delegation in tabs, and progress recorded in the context note. Works
  with documentar-trabalho. Triggers like "abre um space", "fecha o
  space", "retoma o spike", "open a Herdr space", "/close-workspace".
---
# Herdr workspaces (one space per context)

Each substantial piece of work (a spike, a task, a PR, a project) lives in its own Herdr space. The first tab, `Orchestrator`, is the user's main entry point. It coordinates work in separate tabs, consolidates results in the context note (`documentar-trabalho`), and stays open so the user can ask follow-up questions in the same session. The note is the durable source of truth; the live session preserves the conversation.

The trigger is the work itself: "spike", "task", "PR" or "project" open a space. Requests such as "what do you think" or "let's plan" stay in the chat.

Hosts, binary paths, the notes vault and any naming overrides are **configuration**, kept in `<SKILL_DIR>/local/config.md` (gitignored, written by the setup below). Nothing in this skill is tied to a person, a company or a machine.

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Resolve symlinks if needed.

## 0. Load the configuration
1. Read `<SKILL_DIR>/local/config.md`. If it does not exist, run the setup (section 9) before opening a space.
2. From it you get: the coding host (where Herdr Core / `hc` runs), the herdr-app host (the machine the user watches), how to reach each one, binary paths, the default working directory, the notes vault or a pointer to `documentar-trabalho`, folder patterns, optional per-agent naming overrides, any fixed spaces, and the usage-preflight settings (the `ai-usage` command, thresholds, the human gate default and the task dependency field).
3. If a configured path or host is not reachable from this machine, say so and ask; do not invent a new location.

## 1. Architecture
- **Herdr Core** (`hc`) runs on the **coding host** as a terminal server. `hc` on that host deals with terminals. It has no API for spaces or tabs.
- **Spaces and tabs** live in **herdr-app** on the **herdr-app host**, which is the machine the user looks at, connected to the coding host. To create, rename or close a space, run `herdr-app do ...` on the herdr-app host (through that machine's local tools; they may need approval, and the machine has to be on).
- The two hosts may be the same machine or two different ones. Their names, the `--machine` value herdr-app uses for the coding host, and how you reach them come from the config.
- Never launch `herdr-app` with no arguments, because that brings the window to the front.

## 2. Space names
Short and stable, because that is how the space is resumed. The generic default for a task is `TASK - <nome>` (all caps, space, dash, space), whether the work is personal or not.

- Spike: `SPIKE - <tema>`
- Task: `TASK - <nome>`. Example: `TASK - Implantação da biblioteca de skills`
- PR: `PR #<id>`
- Project: `PROJ - <nome>`

Per-agent naming overrides live in the config, for example a work-board pattern such as `BOARD #<n>`. An override applies only in the case it describes. Outside an override, always use `TASK - <nome>`.

Fixed spaces listed in the config (for example a long-lived app space) are never duplicated or changed unless the user asks. Context folders follow the patterns in the config, in kebab-case (for example `<work_root>/spikes/spike-<tema>`).

## 3. Open, pause, resume and close
This skill owns the space lifecycle; `documentar-trabalho` owns how and where the note is written. Progress always goes in that one note.

Every context note (PR, TASK, SPIKE, PROJ) starts with a short **Resume block** so the work can be paused and picked up again. If `documentar-trabalho` is in use, follow its block and keep these fields in sync:

```markdown
## Resume
- State: <in progress | on hold | waiting on author | waiting on review | done>
- Where we stopped: <1 to 3 lines>
- Waiting on: <who or what, or "nothing">
- Next step: <exact, concrete action>
- Workspace and tabs: <space name; Orchestrator tab and folder; worker tabs if relevant>
- Sessions: <Orchestrator session id if available; other relevant session ids>
- Auto-execute after spike: false
- Updated: <dd/mm/yyyy hh:mm>
```

Translate the labels if the vault is in another language.

**Open:** on the herdr-app host, run `herdr-app ls` and `herdr-app status`. If the space already exists, reuse its live orchestrator instead of starting a duplicate. Otherwise look up or create the context note and create the space with `Orchestrator` as its first tab. Start an interactive session using the applicable `ai-usage` route before delegating. Give it the context note and the workspace scope, and record the tab and session ID when available.

**Pause or hand off** (including when work is complete or waiting on someone):
1. Ask the agent in the space to update the Resume block with the real state and the next step. Check the note.
2. Commit the note locally (no push) when the vault is versioned.
3. Leave the workspace, the `Orchestrator` tab and its interactive session open, even when idle. Don't kill, exit or replace that session as part of cleanup. A final report, a pause, or `State: done` is not permission to close.
4. Tell the user where to talk directly to the orchestrator. Let the user decide when to close the workspace.

**Resume** ("go back to PR 1234"):
1. Read the Resume block of the note.
2. Reuse the live `Orchestrator` session if available. If the workspace was closed, recreate it with the same name and `Orchestrator` tab in the recorded folder. Recreate worker tabs only as needed.
3. If the live session is gone, resume its recorded session when supported (for example `claude --resume <id>`); otherwise start clean from the note. Do not overwrite a human draft.
4. Tell the agent to read the note and continue from the next step. Confirm with the user before acting if the external state has changed (new comments, a new commit from the author).

**Close:** only when the user explicitly requests it. `/close-workspace` closes the workspace without marking the work done; `/close-workspace ... done` also marks the work done. Both use the close flow below.

### Close with the `/close-workspace` command

The slash command `/close-workspace [space-name] [done]` runs the close flow. Invoking the command is the user's OK; do not ask for a second confirmation.

- With no name, close the current space (the one the agent is running in). If that is ambiguous, ask which space.
- Never close a fixed space listed in the config (for example a long-lived app space) unless the command names it explicitly.

Steps:
1. Ask the space's agent(s) to update the context note's Resume block (`## Resume`, or `## Retomada` if the vault uses Portuguese) with the real state and the exact next step, or do it yourself. Verify the note.
2. Default is a pause: set `State: on hold` (or `waiting on author` / `waiting on review` when that is the real state). In a Portuguese vault: `Estado: em espera` or `aguardando ...`. With the `done` argument, set `State: done` (`Estado: concluído`).
3. Commit the note locally when the vault is versioned. Do not push the notes repo unless that repo's rules allow it.
4. Stop the agents cleanly in each of the space's tabs (exit Claude or agy). Do not kill processes you did not start, except those in this space's own tabs. Never type into a composer that already has text; if a composer has a human draft, stop and report it, and leave the space open.
5. Close the space with `herdr-app do space.close --id "<space-id>" --confirmed true` on the herdr-app host.
6. Report the note path, the note commit, and what was closed.

To make the command available in Claude Code and in Gemini CLI (agy), link the files in `commands/` after the skill itself is linked (or let `gerenciar-skills/scripts/skills-link` do it):

```bash
mkdir -p ~/.claude/commands ~/.gemini/commands
ln -s <SKILL_DIR>/commands/close-workspace.md ~/.claude/commands/close-workspace.md
ln -s <SKILL_DIR>/commands/close-workspace.toml ~/.gemini/commands/close-workspace.toml
```


## 4. Usage preflight and staged flow

Check remaining limits with `ai-usage` before every stage (spike, the human gate, orchestrator, verifier) and before every delegation round. One reading per round, shared by the subtasks in that round. Do not re-read per subtask: the agy fallback via `hc` takes a few seconds and would only delay the batch. If a provider runs out mid-round, move the task to the other harness (Claude <-> agy).

### Command
Run the script on the **coding host**, where the harnesses are logged in. From another machine, use the access method in the config (for example SSH). The script lives at `<SKILL_DIR>/scripts/ai-usage` and may be linked onto `PATH` as `ai-usage`.

```
ai-usage --pretty
```

Usage readings cost 0 tokens. The JSON has `providers` and `route.stages` (`spike`, `orchestrator`, `worker`, `verifier`), each with `bucket`, `harness`, `model`, `effort` and a `launch` command. The top-level `route` fields `planner` / `workers` / `verifier` are aliases of the bucket, for older readers.

**macOS keychain over SSH (verified 05/12/2026):** an SSH login cannot open the macOS login keychain (`security show-keychain-info` answers "User interaction is not allowed"). Then `agy usage --json` over SSH says "Please sign in", even when the account is logged in on the graphical session. `ai-usage` already handles this: if the direct call fails that way, it reruns `agy usage --json` in a throwaway Herdr Core terminal (`hc run --bg --name ai-usage-agy --cwd <ai_usage_hc_cwd or the user's home> --no-notify --no-parent -- .../agy usage --json`, then `hc wait` / `hc read --lines 400`, and finally `hc kill` + `hc rm`). That terminal inherits the GUI session and reads real usage. Do not reuse a space tab (for example the agy tab) for this. The same limitation explains `docker pull` failures over SSH. Claude does not need the trick: `claude -p "/usage" --output-format json --no-session-persistence` works over SSH, without the keychain.

On Windows or WSL, `security` and the `hc` GUI fallback do not apply. `ai-usage` there only sees harnesses installed and logged in on that OS, which is not the coding host's quota. If the agents run on the coding host, run the script there.

### Thresholds (initial, adjust with data)
1. A bucket with less than 20% left in the 5h window or less than 15% in the week does not get a new worker tab. Below 5%, it gets nothing.
2. Follow `route.stages`. The verifier is always from a different family than the workers (workers on Gemini -> verifier Claude or `agy_claude_gpt`; workers on Claude -> verifier `agy_gemini`).
3. `logged_in: false` (after the GUI fallback) or `null` (unknown): treat as unavailable for critical work and say so. Do not treat an SSH "Please sign in" alone as signed out, and do not try interactive login over SSH.
4. Report a usage line (for example "Claude 59% 5h / 34% week; agy Gemini 100% 5h / 24% week") together with the plan and the per-stage route.

### Models (verified 05/12/2026)
- Spike and orchestrator (strong, reasoning High): `agy --model gemini-4-neon-high` or `claude --model claude-opus-5-5 --effort high` (alias: `opus`). Opus High can also run on agy: `agy --model claude-opus-5-5-high` (the Google Claude/GPT bucket, not the Anthropic subscription).
- Workers (light): `agy --model gemini-4-hydrogen-medium` or `claude --model sonnet --effort medium`. On agy: `agy --model claude-sonnet-5-5-medium`.
- Reserve: `agy --model gemini-4-carbon-medium`. Carbon is in the same Gemini bucket; it cannot escape that quota.
- Start the agent with the `launch` command that `ai-usage` returns. In Herdr: `hc send tXX "<launch command>"` only if the composer is empty.

agy `models` slugs already include the effort (`gemini-4-neon-high`, and so on). The `--effort` flag (low|medium|high|xhigh|max) exists in agy, but combining a slug without a suffix with `--effort` was not tested. Prefer the full slug. In Claude Code, `--model` accepts an alias (`opus`, `sonnet`, `fable`) or the full name; `--effort` accepts low, medium, high, xhigh, max. The full id `claude-opus-5-5` was seen in settings and transcripts; the full Sonnet id in Claude Code did not appear in local transcripts, so use the alias `sonnet`.

### The four stages
1. **Spike.** Run `ai-usage` and start the strong model from the route. If the spike is only to learn, it ends in a note with what was found. If there is actionable work, it becomes a planning board of tasks and subtasks that say what to do (not how). Each task is its own Task note in the vault (see `documentar-trabalho`).
2. **Human gate.** By default, validate the tasks with the user before executing. Record this in the context note's Resume block: `auto_execute_after_spike: false` (in a Portuguese vault: `auto_executar_apos_spike: false`). Only start executing the spike's output on its own when the user releases that, for this context or as a new default.
3. **Orchestrator.** Run `ai-usage` again. A strong model reads the note, looks at each Task's dependency field, and splits what can run in parallel from what is a chain.
4. **Rounds.** Before each round, run `ai-usage` once and use that reading to place the light workers (Hydrogen or Sonnet). Chained tasks wait for the previous result and inputs. Only then does the next round start, with a new reading.

### Task dependencies
On Task notes, use a flat `depends_on` field (in a Portuguese vault: `depende_de`): a list of relative paths to the other Task notes this one depends on. A task enters the round when its status is not done and every dependency is done (or the list is empty). If the vault has a task lister, use it for the open set; the orchestrator still reads the frontmatter for the dependency field, which the lister may not print yet.

### Fallback when a provider runs out
- If the agent reports a limit (read the screen: "limit", "quota", "rate") or the bucket falls below the threshold: do not restart the same harness. Save state in the note (Resume block), open a tab on the other harness (Claude <-> agy) in the same folder, and pass a briefing with where you stopped. Keep the original `Orchestrator` session open; if follow-ups need to move to the fallback tab, name that tab in the note and report. If no provider has headroom, stop, report the reset times (`reset_5h`, `reset_weekly`) and leave the space open.
- A quota reset does not resume work by itself: schedule a new reading at the reset time.
- Never type into a composer that has a draft; open a new tab.

## 5. Commands
Replace placeholders with values from the config.

```
# On the herdr-app host: create a space without stealing focus
herdr-app do space.new --name "SPIKE - Topic" --tab "Orchestrator" --folder "<folder>" --machine <core-machine> --focus false
# On the herdr-app host: new tab
herdr-app do tab.new --name agy --space "<space-id>" --folder "<folder>" --focus false
# On the herdr-app host: rename or close
herdr-app do space.rename --id "<space-id>" --name "new name"
herdr-app do tab.rename --id "<tab-id>" --name "Claude"
herdr-app do space.close --id "<space-id>" --confirmed true

# On the coding host: find the tab's terminal
# (the same terminal is <core-machine>/tXX on the herdr-app host and tXX on the coding host)
hc ls --json
hc read --lines 400 tXX            # confirm the shell is clean
# start the agent
hc send tXX <claude-binary>
hc send tXX <agy-binary>
hc get tXX --json                  # wait until status.state is idle and the composer is empty
# work
hc send tXX "Read briefing.md and ..."
hc wait tXX --timeout 180
hc read --lines 400 tXX
```

## 6. Pitfalls
- `--focus false` is required. Without it, the new space appears and takes the user away from what they were doing.
- On Windows, pass flags as `--key value`. A single JSON blob via PowerShell fails (`args are not JSON`).
- `space.new --argv` / `--task` may open only a shell. Start the agent with `hc send`.
- `hc read` without `--lines` shows only the screen. With 80 to 200 lines the output can come back incomplete, so use 400.
- `hc ls --on <core-machine>` may not exist. Run `hc ls` on the coding host.
- **Never type into a composer that already has text.** It may be the user commenting or a suggestion from the agent; ask the user. `hc send` can wait up to 60s for a person's draft.
- If the coding-host shell shows an updater prompt, dismiss it before sending work.
- Do not touch spaces that belong to other contexts, and do not kill anything you did not start.

## 7. Delegate
- Before starting an agent, run the preflight (`ai-usage`) and use the `launch` command from `route.stages` for the current stage.
- Keep the `Orchestrator` tab interactive. Use separate tabs for delegated workers and verification. Extra tabs only when they earn their place. The user may also open their own.
- Write a briefing as a file in the context folder and tell the agent to read it. The briefing has a summary, findings, where you stopped, the note path, the request, and what is forbidden.
- Forbidden without the user's explicit OK: posting to GitHub, committing in someone else's repo, pushing, deploying, and deleting data. Respect each project's remote rules.
- Verify the result for real (read files, run tests) before you report.

### Close finished worker and verifier tabs

The orchestrator closes only the worker and verifier tabs it opened for this workspace. Close each when its assignment is finished, the result and evidence are recorded in the context note, and that session is no longer needed for fixes or re-verification. Check again at handoff for any finished tabs left open.

1. Match the workspace, tab and terminal IDs using `herdr-app ls` and `hc get <terminal> --json`. Immediately before closing, confirm the agent is not working and inspect the current composer with `hc read --lines 400 <terminal>`. `idle` or `done` alone does not rule out a human draft. If ownership, activity or the composer is unclear, leave the tab open and report why.
2. Run `hc kill <terminal>` on the coding host for that worker or verifier only. Refresh `herdr-app ls` and check that the tab is gone and the interactive orchestrator session is still live. If the tab remains, report it; do not close the whole workspace to remove it.
3. Keep the workspace, the `Orchestrator` tab, any active fallback orchestrator, user-opened tabs and unrelated tabs open. Leave the explicit `/close-workspace` flow separate from worker cleanup.

## 8. Report to the user
Lead with the result, what was verified, and what's left. Give the note path and the exact workspace and tab (normally `<space name> → Orchestrator`) where the user can ask follow-up questions directly. Before reporting the session is still available, check the tab and terminal. Do not close them after sending the summary.

## 9. Setup (first use, or when the user asks to reconfigure)
Keep it conversational. Ask concise questions, show detected defaults, then write `<SKILL_DIR>/local/config.md` using [templates/config.example.md](templates/config.example.md) as the shape.
1. **Hosts:** which machine runs Herdr Core (`hc`)? Which machine runs `herdr-app` (the one the user watches)? Are they the same? How do you reach each one from here? What `--machine` value does herdr-app use for the coding host?
2. **Binaries and paths:** where are `hc`, `claude` and `agy` on the coding host? What is the default working directory? Is a `PATH` prefix needed?
3. **Notes:** vault path, or follow the `documentar-trabalho` local config. Folder patterns for spikes, tasks, PRs and projects. Name of the Task dependency field (`depends_on`, or `depende_de` in a Portuguese vault).
4. **Usage preflight:** run `scripts/ai-usage` on the coding host. Optionally link it onto `PATH`. Set `AI_USAGE_HC_CWD` (or `ai_usage_hc_cwd` in the config) to a safe working directory for the throwaway `hc` terminal used when agy cannot read the macOS keychain over SSH; the default is the user's home. Confirm the human-gate default (`auto_execute_after_spike: false` unless the user changes it).
5. **Naming overrides:** does any agent use a pattern other than `TASK - <nome>`? Record the agent, the case it applies to, and the pattern.
6. **Fixed spaces:** any long-lived spaces that must not be duplicated or changed unless asked.
7. Create `local/` if it is missing. It is gitignored (`*/local/` in the library root). Do not put secrets in it.

## 10. Rules
- Keep the workspace and its live `Orchestrator` open after handoff. Only an explicit user request, including `/close-workspace`, authorizes closing them.
- No secrets, passwords or tokens in this skill, in `local/config.md` or in briefings.
- The next step must stay explicit in the note and in the reply.
- When in doubt, ask.
