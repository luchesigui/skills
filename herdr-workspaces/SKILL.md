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

Each substantial piece of work (a spike, a task, a PR, a project) lives in its own Herdr space. The user can watch the reasoning, comment, open tabs and take over. The bot delegates research and questions to the coding harnesses in those tabs and comes back with the final answer. Combine this with `documentar-trabalho`: progress goes in the context note, which is the source of truth. The space is only a disposable view.

The trigger is the work itself: "spike", "task", "PR" or "project" open a space. Requests such as "what do you think" or "let's plan" stay in the chat.

Hosts, binary paths, the notes vault and any naming overrides are **configuration**, kept in `<SKILL_DIR>/local/config.md` (gitignored, written by the setup below). Nothing in this skill is tied to a person, a company or a machine.

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Resolve symlinks if needed.

## 0. Load the configuration
1. Read `<SKILL_DIR>/local/config.md`. If it does not exist, run the setup (section 8) before opening a space.
2. From it you get: the coding host (where Herdr Core / `hc` runs), the herdr-app host (the machine the user watches), how to reach each one, binary paths, the default working directory, the notes vault or a pointer to `documentar-trabalho`, folder patterns, optional per-agent naming overrides, and any fixed spaces.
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
The context note is the source of truth. Closing the space loses nothing if the note is up to date. This skill owns the space lifecycle; `documentar-trabalho` owns how and where the note is written. Progress always goes in that one note.

Every context note (PR, TASK, SPIKE, PROJ) starts with a short **Resume block** so the work can be paused and picked up again. If `documentar-trabalho` is in use, follow its block and keep these fields in sync:

```markdown
## Resume
- State: <in progress | on hold | waiting on author | waiting on review | done>
- Where we stopped: <1 to 3 lines>
- Waiting on: <who or what, or "nothing">
- Next step: <exact, concrete action>
- Workspace and tabs: <space name; tabs and folders>
- Sessions: <agent session ids, if any>
- Updated: <dd/mm/yyyy hh:mm>
```

Translate the labels if the vault is in another language.

**Open:** on the herdr-app host, run `herdr-app ls` and `herdr-app status`. If the space already exists, resume in it. Otherwise create it, look up the context note (in the vault or in the project's notes) and create one if it is missing.

**Pause** ("we're stopping for now", or a PR waiting on approval or on the author):
1. Ask the agent in the space to update the Resume block with the real state and the next step. Check the note.
2. Commit the note locally (no push) when the vault is versioned.
3. Close the space with `space.close`. The terminals die; the note stays.
4. Do not keep idle spaces open.

**Resume** ("go back to PR 1234"):
1. Read the Resume block of the note.
2. Recreate the space with the same name, the same tabs and the same folders.
3. Start the coding agent. If the note has a session id and that session still exists, use the agent's resume flag (for example `claude --resume <id>`); otherwise start clean.
4. Tell the agent to read the note and continue from the next step. Confirm with the user before acting if the external state has changed (new comments, a new commit from the author).

**Close for good:** only with the user's OK. The `/close-workspace ... done` command counts as that OK. Mark `State: done` in the note, commit locally if the vault is versioned, and close the space.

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

## 4. Commands
Replace placeholders with values from the config.

```
# On the herdr-app host: create a space without stealing focus
herdr-app do space.new --name "SPIKE - Topic" --tab "Claude" --folder "<folder>" --machine <core-machine> --focus false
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

## 5. Pitfalls
- `--focus false` is required. Without it, the new space appears and takes the user away from what they were doing.
- On Windows, pass flags as `--key value`. A single JSON blob via PowerShell fails (`args are not JSON`).
- `space.new --argv` / `--task` may open only a shell. Start the agent with `hc send`.
- `hc read` without `--lines` shows only the screen. With 80 to 200 lines the output can come back incomplete, so use 400.
- `hc ls --on <core-machine>` may not exist. Run `hc ls` on the coding host.
- **Never type into a composer that already has text.** It may be the user commenting or a suggestion from the agent; ask the user. `hc send` can wait up to 60s for a person's draft.
- If the coding-host shell shows an updater prompt, dismiss it before sending work.
- Do not touch spaces that belong to other contexts, and do not kill anything you did not start.

## 6. Delegate
- Claude in one tab for code, review and investigation; agy in another for design or a second opinion. Extra tabs only when they earn their place. The user may also open their own.
- Write a briefing as a file in the context folder and tell the agent to read it. The briefing has a summary, findings, where you stopped, the note path, the request, and what is forbidden.
- Forbidden without the user's explicit OK: posting to GitHub, committing in someone else's repo, pushing, deploying, and deleting data. Respect each project's remote rules.
- Verify the result for real (read files, run tests) before you report.

## 7. Report to the user
Final answer first. Then the space name, what each agent finished, and the path of the note. The user can enter the space if they want to go deeper.

## 8. Setup (first use, or when the user asks to reconfigure)
Keep it conversational. Ask concise questions, show detected defaults, then write `<SKILL_DIR>/local/config.md` using [templates/config.example.md](templates/config.example.md) as the shape.
1. **Hosts:** which machine runs Herdr Core (`hc`)? Which machine runs `herdr-app` (the one the user watches)? Are they the same? How do you reach each one from here? What `--machine` value does herdr-app use for the coding host?
2. **Binaries and paths:** where are `hc`, `claude` and `agy` on the coding host? What is the default working directory? Is a `PATH` prefix needed?
3. **Notes:** vault path, or follow the `documentar-trabalho` local config. Folder patterns for spikes, tasks, PRs and projects.
4. **Naming overrides:** does any agent use a pattern other than `TASK - <nome>`? Record the agent, the case it applies to, and the pattern.
5. **Fixed spaces:** any long-lived spaces that must not be duplicated or changed unless asked.
6. Create `local/` if it is missing. It is gitignored (`*/local/` in the library root). Do not put secrets in it.

## 9. Rules
- Close a space for good only with the user's OK. The `/close-workspace` command counts as that OK.
- No secrets, passwords or tokens in this skill, in `local/config.md` or in briefings.
- The next step must stay explicit in the note and in the reply.
- When in doubt, ask.
