---
name: herdr-gateway
description: >-
  Use in any gateway (Hermes, Grokbot, Raycast, a terminal chat) when a
  request is substantial work that should run on the coding host: open or resume a Herdr space, start the orchestrator
  that ai-usage picks, hand it a briefing, collect the result and relay it
  back. Also pauses and closes spaces. Needs shell access to the coding
  host. Triggers like "abre um space", "manda pro herdr", "retoma o space",
  "status do trabalho X", "fecha o space", "/close-workspace".
---

# Herdr gateway (hand work to an orchestrator and bring the result back)

## When to use
Delegate substantial work from a chat gateway to a Herdr space, or check, resume, pause, and close spaces.

## When NOT to use
Do not use for quick questions or in-space orchestration (`herdr-orchestrator`).

## Workflow
Load config, check `ai-usage`, open or match the space with `briefing.md`, launch the orchestrator, and relay `result.md`.

## Output and limits
Relays space status and results; missing host access stops immediately, and it never pushes, posts, or deletes without approval.

The gateway is whoever the user is talking to. It does not do substantial implementation itself: by default it opens a Herdr space, starts an orchestrator there (which follows `herdr-orchestrator`), waits for the result and relays it. The orchestrator plans the spike in that same session; never create a separate spike agent. Only when the user explicitly asks for a direct worker, start a `Worker` instead. For an already-running workspace, resume the recorded target role (Orchestrator or Worker); send follow-up feedback to that tab with `hc send` only after checking the composer is clear, then read back the terminal to verify the exact instruction arrived. Batch tightly related refinements into the same review and release, preserving explicit exclusions. The context note (`documentar-trabalho`) is the durable source of truth; the target tab keeps the conversation. For review or approval requests, resolve the existing durable decision note before asking the user to re-approve recorded policy. Distinguish approval to create or verify an artifact from approval to commit or push: keep the changes local and the release gate explicit until the separate release approval is given.

For cross-agent messaging outside Herdr, inspect the actual channel and transport before assuming an account grant exposes a bot API. If the agents are Telegram bots, a `telegram:<bot-user-id>` send can be rejected by Telegram's bot-to-bot restriction; a successful attempt must not be assumed from access to the human's Telegram profile. Check a supported peer/API-server route (for Hermes, `hermes peer`) or ask the user to relay one concise message. Do not register a peer or request/store API credentials without the remote operator's informed approval. Treat SSH/firewall requests as security-sensitive: relay only the owner's explicit scope, restrict access to the named tailnet device/key, never open router/public ingress or disable the firewall, and require read-back evidence before claiming access is ready.

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Resolve symlinks if needed.

## 0. Requirements and configuration
1. Read `<SKILL_DIR>/local/config.md`. If it is missing but `<SKILL_DIR>/../herdr-workspaces/local/config.md` exists (old name of this skill), move it here. Otherwise run the setup (section 7).
2. This gateway needs: a shell on the **coding host** (directly, or through `coding_host_access`), `herdr-app` reachable on the **herdr-app host** (it needs a live GUI session there), and read access to the context folder. If one is missing, say which and stop; do not simulate the steps.
3. If a configured path or host is not reachable, say so and ask; do not invent a location.

## 1. Decide whether to open a space, and which kind
The trigger is the work itself: substantial work opens a space; questions, opinions, quick lookups and errands stay in the gateway.

This skill defines no workspace kinds. Each user or gateway lists its own in the config (`Workspace kinds`): the kind, when it applies, the space name pattern and the context folder pattern. Pick the kind that matches the request; if none fits or two fit, ask. If the config lists no kinds, ask the user for a short space name and use a kebab-case folder under `default_cwd`. The orchestrator never depends on the kind.

Fixed spaces from the config are never duplicated or changed unless the user asks.

## 2. Open (or resume)
On the herdr-app host, run `herdr-app ls`. If the space already exists, resume it (section 4) instead of creating a duplicate.

1. Create or open the context folder and its note through `documentar-trabalho`, with the Resume block. Fill `Gateway` with this gateway's name.
2. Run `ai-usage --pretty` on the coding host and take `route.stages.orchestrator`. If it is `null`, report the reset times and stop. Harness rule: agy runs Gemini models only; Anthropic models run only through the `claude` CLI. Nunca rode modelos Anthropic pelo agy, nem modelos Gemini fora do agy.
3. Create the space without stealing focus:
   `herdr-app do space.new --name "<name>" --tab "Orchestrator" --folder "<ctx_dir>" --machine <core-machine> --focus false`
4. On the coding host, find the tab's terminal (`hc ls --json`), confirm the shell is clean (`hc read --lines 400 tXX`), then `hc send tXX "<launch>"` and wait until `hc get tXX --json` shows idle with an empty composer.
5. Write `<ctx_dir>/briefing.md` from [templates/orchestrator-briefing.md](templates/orchestrator-briefing.md) and `<ctx_dir>/result.md` with `status: running` (format in section 3).
6. `hc send tXX "Read briefing.md and follow the herdr-orchestrator skill."`
7. Record the space, tab, terminal and session id in the Resume block.
8. Answer the user right away: what was opened, the orchestrator model, and how the result will come back. Do not hold a chat open for a long task.

## 3. Bring the result back
The orchestrator writes `<ctx_dir>/result.md`. Its frontmatter is the contract:

```markdown
---
status: running | needs_input | done | blocked
updated: <ISO 8601 with offset>
question: <only when needs_input: what the user must decide>
---
<summary for the user: result, what was verified, what is left, next step, note path, where to follow up>
```

Read it with `<SKILL_DIR>/scripts/await-result <ctx_dir>` on the coding host. It prints one JSON line (`status`, `updated`, `question`, `body`). With `--timeout <s>` it waits until the status leaves `running` (exit 0), or exits 2 when time runs out.

- **Gateways that can run things in the background** (Hermes, Grokbot): run `await-result <ctx_dir> --timeout <long>` in the background and message the user when it returns.
- **Request/response gateways** (Raycast chat): do not block. When the user asks for the status, run `await-result` once and answer from it.
- If the config sets a `notify_command` for this gateway, the briefing carries it and the orchestrator runs it after writing `result.md`. That is optional; `await-result` always works.

Relay by status:
- `needs_input` (for example the human gate after a spike): show `question` to the user. Send the answer to the `Orchestrator` tab only if its composer is empty (`hc read --lines 400`); otherwise open a new tab and report.
- `done`: relay the body. Say where to follow up (`<space> → Orchestrator`). Do not close anything.
- `blocked`: relay the reason and any reset times.

## 4. Resume, pause and close
**Resume** ("volta no PR 1234"): read the note's Resume block. Reuse the live `Orchestrator` if it is there. If the space was closed, recreate it with the same name and folder; if the session is gone, resume it when the harness supports it (`claude --resume <id>`), otherwise start a new orchestrator from the note. Confirm with the user before acting if external state changed (new comments, new commits).

**Pause:** ask the orchestrator to update the Resume block, check it, and commit the note locally if the vault is versioned. Leave the space and the `Orchestrator` session open. A pause, a final report or `State: done` is not permission to close.

**Close** only on an explicit request. `/close-workspace [space-name] [done]` is that request; run it end to end with no questions: no second confirmation and no "how do you want to finish?" options.
1. **Find the space.** With a name, close that space. With no name, the command is running inside the space to close: find your own terminal, then read `herdr-app status` (focused space and agent terminal) and `hc get <own-terminal> --json` (`labels.herdr.space` / `labels.herdr.tab`), and match them against `herdr-app ls`. Do not ask which space; ask only if the space still cannot be identified. Never close a fixed space unless the command names it.
2. **Consolidate.** Check that the space's work is in its context note. If anything is missing, write it in yourself: the Resume block with the real state and the exact next step, plus decisions, findings and links. Set `on hold` by default (or `waiting on ...` when true); `done` with the `done` argument. Verify the note and commit it locally (never push the notes repo unless its rules allow).
3. **Close the other tabs.** In every other tab of the space, end the agent with `hc kill <terminal>` on the coding host, after `hc read --lines 400 <terminal>` shows its composer is empty. Do not send `/quit` with `hc send`: from another agent's terminal hc wraps it as `<hc from=...>`, and the agent takes it as a prompt. Never kill a terminal whose composer has a human draft; report it and leave that tab open. If a tab is left open for a draft, stop here and leave the space open too.
4. **Report first.** Write the report now: the note path, the note commit (or "vault not versioned"), what was closed and the log path of step 5. The session ends with the space, so the report must go out before the detached close starts.
5. **Close the space and your own terminal last**, from a detached process that outlives the session, logging to a file:
   ```bash
   setsid nohup bash -c 'sleep 3; herdr-app do space.close --id "<space-id>" --confirmed true; sleep 3; hc kill <own-terminal>; hc ls' >"<log>" 2>&1 &
   ```
   The final `hc kill` makes sure no terminal survives with `keep: true`. If `setsid` is not installed (macOS), start the same `nohup bash -c '...'` in a new session with Python: `nohup python3 -c 'import os,sys; os.setsid(); os.execvp("bash", ["bash","-c", sys.argv[1]])' '<same script>' >"<log>" 2>&1 &`. When the closer runs outside the space (a gateway), omit `hc kill <own-terminal>`.

The command files live in `commands/` and are linked by `gerenciar-skills/scripts/skills-link`.

## 5. Pitfalls
- Always `--focus false`. Never run `herdr-app` with no arguments: it brings the window to the front.
- On Windows, pass flags as `--key value`; a JSON blob through PowerShell fails.
- `space.new --argv` / `--task` may open only a shell; start the agent with `hc send`.
- Use `hc read --lines 400`; fewer lines can come back incomplete. Run `hc ls` on the coding host (`--on` may not exist).
- Dismiss an updater prompt in the coding-host shell before sending work.
- `hc` on the coding host only handles terminals; it has no space or tab API. Create, rename and close spaces and tabs with `herdr-app` (`space.rename --id "<space-id>" --name "<name>"`, `tab.rename --id "<tab-id>" --name "<name>"`).
- The same terminal is `<core-machine>/tXX` on the herdr-app host and `tXX` in `hc` on the coding host.
- `hc send` waits for a person's unfinished draft before it types; still check with `hc read --lines 400` first and never use `--force` on a composer with text.
- A loose `hc` terminal with no space ends with `hc kill <terminal> && hc rm <terminal>` (`rm` only works on a finished terminal).
- Do not touch other contexts' spaces and do not kill what you did not start.

## 6. Rules
- Forbidden without the user's explicit OK, for the gateway and everything it starts: posting to GitHub, committing in someone else's repo, pushing, deploying, deleting data, sending messages or e-mails in the user's name.
- No secrets in the config, briefings, notes or `result.md`.
- The next step stays explicit in the note and in the reply.

## 7. Setup (first use, or to reconfigure)
Ask concise questions, show detected defaults, then write `<SKILL_DIR>/local/config.md` from [templates/config.example.md](templates/config.example.md).
1. Hosts: which machine runs Herdr Core (`hc`), which runs `herdr-app`, how to reach each from this gateway, and the `--machine` value for the coding host.
2. Binaries and paths on the coding host: `hc`, `claude`, `agy`, `codex`, default working directory, optional `PATH` prefix, where `ai-usage` lives.
3. Notes: reuse the `documentar-trabalho` config.
4. Gateways: name of each gateway and an optional `notify_command`.
5. Workspace kinds (the user's own: kind, when, name pattern, folder pattern) and fixed spaces.
6. Human gate default (`auto_execute_after_spike: false` unless the user changes it) and the Task dependency field name.
7. Create `local/` if missing (gitignored). No secrets.
