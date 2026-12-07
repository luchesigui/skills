---
name: onboarding
description: >-
  Entry point for any agent joining this workflow. Checks whether the
  harness is already aligned, configures only what is missing, and
  otherwise just loads what the current task needs. Use at the start
  of a session, when a new harness appears, or for "alinhar o agente",
  "onboard this agent", "configure the workflow".
---

# Onboarding (align the agent to the workflow)

This skill is the front door. Any agent starts here, then uses the other skills as needed.

There are two modes:

- **Gaps found, or the user asked to align the agent.** Check the current state, configure only what is missing, and end with the report in section 12.
- **Already aligned.** Load `local/config.md` and only the skills the current task needs, then continue that task. Do not rerun setup, do not rewrite rules, and do not print the onboarding report.

The procedure is idempotent: look first, change only gaps, leave a correct setup untouched.

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Resolve symlinks if needed. Machine or person specific values live in `<SKILL_DIR>/local/config.md` (gitignored). This skill must work without that file; when a path or host rule is required and the file is missing, run the setup in section 11 or ask. Do not invent those values.

## Rules that apply while you run this skill

- Do not commit or push in any repository.
- Do not invent paths: confirm them on disk.
- Do not print tokens, keys or `.env` files.
- Before changing a config or memory file, copy it to `<file>.bak-YYYYMMDD` (the date in the user's timezone, or the machine's local date if the timezone is unknown).
- Never type into a Herdr composer that already has text.

## 0. Load the local configuration

1. Read `<SKILL_DIR>/local/config.md` if it exists. That is where the notes vault path, host roles, host routing and any harness path overrides live.
2. If the file is missing, continue with the generic defaults in this skill. Offer or run the setup (section 11) when the current task needs a machine specific path.

## 1. Discover who you are and where rules live

Identify the harness and the file used for permanent instructions. Confirm each path on disk. Typical locations:

- Codex: `~/.codex/AGENTS.md`
- Claude Code: `~/.claude/CLAUDE.md`
- agy / Gemini: `~/.gemini/GEMINI.md`
- Hermes: `~/.hermes/memories/MEMORY.md` plus `SOUL.md`

If this harness is not in the list, find its conventional file. If none exists, create it only after you have confirmed the harness name and the path on disk.

Also confirm whether the harness binary is on `PATH`. If it is not, locate it on disk and record the path in the report. Do not assume a tool is missing just because it is not on `PATH`. A different rules path in `local/config.md` wins over the defaults above.

## 2. Check the current state

Build a checklist. Change nothing yet.

- **(a) Harness and rules file.** Does the file exist? Does it already contain the workflow summary from `templates/rules-block.md`, or a clear pointer to this skill?
- **(b) Skills library.** Find the clone with the same search order as `gerenciar-skills` (env `SKILLS_REPO`; the parent of `<SKILL_DIR>` after resolving symlinks; `~/Projects/skills`; `~/Dev/skills`; `/home/box/agent-data/skills-repo`). Confirm `git -C <dir> remote get-url origin` ends in `luchesigui/skills.git`.
- **(c) Linked skills.** Which library skills are already linked into this harness (`~/.claude/skills`, `~/.agents/skills`, `~/.gemini/config/skills`, or a `--target` from local config)?
- **(d) This skill's local config.** Is `<SKILL_DIR>/local/config.md` present and readable?
- **(e) Related skill config.** If `documentar-trabalho` or `herdr-workspaces` will be used, do they have their own `local/` config?
- **(f) Usage preflight.** Is `ai-usage` available on the coding host (`herdr-workspaces/scripts/ai-usage`, optionally on `PATH`)?

The harness is **already aligned** when all of the following are true:

1. The rules file exists and already carries the workflow summary, or points at this skill.
2. The library skills this harness needs are correctly linked.
3. `local/config.md` exists whenever this machine uses machine specific paths or host routing.

If it is already aligned, go to section 10.

## 3. Configure only what is missing

Skip any item that already looks correct.

1. **Rules file.** If it is missing, create it. If it exists but lacks the workflow summary, append `templates/rules-block.md` (backup first). Do not rewrite a file that already has the summary. Keep the block short and do not duplicate what the skills already explain.
2. **Link skills.** From the library root, run `gerenciar-skills/scripts/skills-link --dry-run` first. If the dry run only proposes creating new symlinks into the default targets (or a `--target` from local config), run it again without `--dry-run`. If it would skip or collide with a real folder, or with a link that points elsewhere, stop and report. Do not edit harness folders by hand. Do not relink a skill that is already correctly linked.
3. **Local config.** If `<SKILL_DIR>/local/config.md` is missing and the values are known or the user already gave them, write it from `templates/config.example.md`. Otherwise ask, or keep generic defaults when the current task does not need those paths.
4. Stop after filling the gaps. Then go to section 12.

## 4. Shared skills library

The public repo `luchesigui/skills` is the shared library. One clone per machine; find it as in section 2(b), or follow `gerenciar-skills`. Link skill by skill, never the whole folder. Default targets: `~/.claude/skills`, `~/.agents/skills` (Codex and others), `~/.gemini/config/skills`. Person or machine specific data lives in each skill's gitignored `local/`. A weekly job on Thursday 10:00 America/Sao_Paulo runs `skills-sync` (`git pull --rebase`); it stops if there is a conflict. The repo is public and generic: no client work, no private hosts, no person specific paths.

Current library skills you should know:

- `onboarding` (this skill): the entry point.
- `gerenciar-skills`: find the repo, link, sync, add or update a skill, push, resolve conflicts.
- `herdr-workspaces`: one visible space per context, plus usage preflight and model routing.
- `documentar-trabalho`: how much to write down, and where the note lives.
- `review-pr`: evidence-based pull request review.

## 5. Skills rule

You may create and adjust skills freely in your own harness folder, including automatic creation after a task. You only write, change, commit or push to the shared library when the user explicitly asks to save a skill there. If you think a local skill belongs in the library, suggest it and wait.

## 6. Herdr: one space per context

Substantial work runs in a visible Herdr space so the user can watch and comment. Types and default names:

- Spike: `SPIKE - <tema>`
- Task: `TASK - <nome>`
- PR: `PR #<id>`
- Project: `PROJ - <nome>`

Delegation happens in tabs (Claude, agy, Codex, or whatever the config lists). Never type into a composer that already has text; open a new tab instead. Each context has a note with a resume block and an explicit next step (`documentar-trabalho`). Closing the space loses nothing if the note is up to date. When the user runs `/close-workspace`, that is already the OK to update the note, commit it and close the space. Details, hosts, binaries and naming overrides are in `herdr-workspaces`.

## 7. Agent flow

Follow `herdr-workspaces` (usage preflight and staged flow) for commands, model slugs and fallback. The shape is:

1. Before every stage and every round, run `ai-usage` and pick a model that still has quota.
2. A spike uses a strong model with reasoning High (Gemini 4 Neon High or Claude Opus High). If the spike is only to learn, it ends in a note. If there is actionable work, it becomes a board of tasks and subtasks that say what to do, not how.
3. The user validates those tasks before any execution, unless they change that default for this context.
4. An orchestrator with a strong model reads the note and uses the dependency field (`depends_on`, or `depende_de` in a Portuguese vault) to split what can run in parallel from what must run in a chain.
5. Workers use light models (Gemini 4 Hydrogen or Claude Sonnet). Carbon is a rare reserve and sits in the same Gemini bucket, so it cannot escape that quota.
6. Thresholds: below 20% left in the 5h window or below 15% in the week, do not start a new worker. Below 5%, start nothing.
7. The verifier comes from the other model family. Nobody reports a result without verifying it for real.

## 8. Documentation

Use `documentar-trabalho` to decide how much to record and which note to update. The vault path, folder map and note format come from that skill's `local/` config (they may also appear in this skill's `local/config.md`). When that skill says the vault is versioned, local commits are fine; never push and never rewrite history. Before rediscovering something, consult the skills, the notes vault and any indexer named in the local config.

## 9. Limits that apply to everyone

- Push, PR, merge and deploy only with the user's OK.
- Never send a message or email in the user's name without approval.
- The next step must always be explicit, in the note and in the reply.
- Host routing (which machine runs which kind of work) lives in `local/config.md`. If that file names a restriction, follow it. If the file is absent, do not invent a restriction.

## 10. Already aligned: load what the task needs and continue

When section 2 says the harness is already aligned:

1. Read `local/config.md` if it exists, and follow any host routing in it.
2. Load only the skills the current task needs (for example `herdr-workspaces`, `documentar-trabalho`, `gerenciar-skills`, `review-pr`).
3. Continue the user's request. Do not rewrite files. Do not print the report in section 12.

## 11. Setup (first use, or when the user asks to reconfigure)

1. Create `<SKILL_DIR>/local/` if it is missing. It is gitignored (`*/local/` at the library root). Do not put secrets in it.
2. If `local/config.md` is missing, copy `templates/config.example.md` to `local/config.md`.
3. Fill in the notes vault path, coding host role, any host restrictions, indexer, language and timezone. Ask the user for values you cannot confirm on disk. If `documentar-trabalho` or `herdr-workspaces` already have a `local/config.md`, reuse those values instead of inventing new ones.
4. Confirm with `git -C <library-root> status --ignored --oneline -- <SKILL_DIR>/local/` that the file is ignored.
5. Then return to section 2 and continue from there.

## 12. Final report

Write this report only after a run that changed something, or when the user asked to align the agent. Reply with:

- **(a)** who you are (harness and model) and where you stored the rules;
- **(b)** exactly what you changed and where (files, config keys, memory entries, skill links), including the backups you created;
- **(c)** what you could not apply, and why;
- **(d)** a 5-line summary of the flow, in your own words.

If nothing was missing, skip this report and start the work (section 10).
