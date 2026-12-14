---
name: onboarding
description: >-
  One-time setup of a new gateway or harness (Hermes, Grokbot, Raycast,
  Claude Code, Codex, agy) for this workflow: writes the short rules
  block, links the library skills, fills local config and checks the
  gateway can reach the coding host. Use only for a new harness or when
  the user asks to realign one ("alinhar o agente", "onboard this
  agent"), never at the start of ordinary sessions.
---

# Onboarding (set up a new gateway or harness once)

## When to use
Run once to set up or realign a gateway or coding harness for the skills and Herdr workflow.

## When NOT to use
Do not use in normal sessions or to push skills (`gerenciar-skills`).

## Workflow
Find the harness rules file, back it up, insert the rules block, link skills, configure `local/config.md`, and test reach.

## Output and limits
Reports changes and backups; conflicts or failed checks stop immediately, and it never commits or prints secrets.

After this runs once, the harness never needs it again: the rules block and the linked skills carry the workflow. Look first, change only gaps, leave a correct setup untouched.

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Machine or person specific values live in `<SKILL_DIR>/local/config.md` (gitignored). Do not invent paths or hosts; confirm them on disk or ask.

While running this skill: do not commit or push anywhere, do not print tokens, keys or `.env` files, and copy any config or memory file to `<file>.bak-YYYYMMDD` before changing it.

## 1. Identify the harness and its rules file
Confirm on disk. Typical locations:
- Claude Code: `~/.claude/CLAUDE.md` · Codex: `~/.codex/AGENTS.md` · agy / Gemini: `~/.gemini/GEMINI.md`
- Hermes: `~/.hermes/memories/MEMORY.md` plus `SOUL.md`
- Raycast: no rules file; it reads skills from `~/.claude/skills` and `~/.agents/skills` on its own. Put the rules block in its custom instructions setting, if it has one.
- Anything else (Grokbot, a new tool): find its conventional file or setting. Create one only after confirming the harness and the path.

A path in `local/config.md` wins over these defaults. Also note where the harness binary is, even if it is not on `PATH`.

## 2. Check, then fill only the gaps
1. **Rules.** Does the rules file already carry [templates/rules-block.md](templates/rules-block.md) (or an equivalent pointer)? If not, append it (backup first). Never duplicate it.
2. **Skills.** Find the library clone (env `SKILLS_REPO`, the parent of `<SKILL_DIR>` after `readlink -f`, `~/Projects/skills`, `~/Dev/skills`) and confirm `origin` ends in `luchesigui/skills.git`. Run `gerenciar-skills/scripts/skills-link --dry-run`; if it only proposes new links (or a `--target` from the config, for example the harness's own skills folder), run it for real. On any `CONFLICT`, stop and report. Gateways need `herdr-gateway`, `documentar-trabalho` and `ai-usage`; harnesses that run on the coding host as orchestrators also need `herdr-orchestrator`.
3. **Local config.** If this machine has host routing or a non-default rules path and `local/config.md` is missing, write it from [templates/config.example.md](templates/config.example.md), reusing values already in `herdr-gateway/local/config.md` or `documentar-trabalho/local/config.md`.
4. **Gateway reach** (skip for harnesses that are never a gateway). With the values in `herdr-gateway/local/config.md`, confirm from this harness: a shell on the coding host (`hc ls`), `herdr-app ls` on the herdr-app host, `ai-usage --pretty`, and `herdr-gateway/scripts/await-result` on any context folder. If one fails, report what is missing; do not work around it. Add the gateway (and an optional `notify_command`) to the `Gateways` list in that config.

## 3. Report
Only after a run that changed something, or when the user asked to align the agent:
- **(a)** the harness and model, and where the rules live;
- **(b)** exactly what changed and where (files, config keys, skill links), with the backups;
- **(c)** what could not be applied, and why;
- **(d)** a 5-line summary of the flow in your own words.

If nothing was missing, say so in one line and continue with the user's request.

## Skills rule
You may create and adjust skills in your own harness folder freely. Write, commit or push to the shared library only when the user explicitly asks to save a skill there (`gerenciar-skills`). If a local skill seems to belong in the library, suggest it and wait.
