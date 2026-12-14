# skills

A personal, shared library of agent skills. Each top-level folder is one skill (`<name>/SKILL.md` plus optional scripts, templates and references). Skills are meant to be generic: anything specific to a person, company or machine is created by the skill's own setup in a gitignored `local/` folder and is never committed.

A new gateway or harness runs the `onboarding` skill once; after that the short rules block and the linked skills carry the workflow.

## Flow

```text
gateway (Hermes, Grokbot, Raycast, ...)   herdr-gateway: opens a Herdr space, starts the orchestrator ai-usage picks
  -> Orchestrator tab (strong model)      herdr-orchestrator: spike -> human gate -> rounds of microtasks -> verifier
       -> worker tabs (light models)      only their briefing; report back; tab closed when accepted
  <- result.md                            gateway reads it (await-result) and relays it to the user
documentar-trabalho                       the context note is the durable record for all of them
```

## Sharing behavior

Follow links from the real directory of the calling skill (resolve symlinks first). Read only the named section or reference. The caller keeps control of delivery, permissions and writes. A “When NOT to use” pointer selects another entry point; it is not an instruction to run both skills. Missing dependencies never authorize a fallback write.

## Skills

| Skill | What it does |
|---|---|
| [`humanize-text`](humanize-text/) | Draft or edit messages in English or PT-BR using the writer's voice and the reader's context. |
| [`discuss`](discuss/) | Challenge a proposal and settle design choices one question at a time in the existing context note. |
| [`explain`](explain/) | Walk through a concept, code path or PR round without starting a review. |
| [`tldr`](tldr/) | Condense a reply or document to the result, caveats and pending decision. |
| [`onboarding`](onboarding/) | One-time setup of a new gateway or harness: rules block, skill links, local config, reach to the coding host. |
| [`review-pr`](review-pr/) | Evidence-based GitHub pull request review with parallel specialist agents, deterministic gating and your own voice. |
| [`documentar-trabalho`](documentar-trabalho/) | Keep one note per task, sort follow-ups and surface blockers or overdue commitments. |
| [`gerenciar-skills`](gerenciar-skills/) | Manages this library: list skills, check sync status, add or update a skill, push, resolve conflicts. |
| [`herdr-gateway`](herdr-gateway/) | For gateways: open or resume a Herdr space per context, start the orchestrator, bring `result.md` back to the user. `/close-workspace` pauses or finishes a space. |
| [`herdr-orchestrator`](herdr-orchestrator/) | For the orchestrator inside a space: plan, split into microtasks for light models, delegate in rounds, verify with another model family, close finished tabs, write the result. |
| [`ai-usage`](ai-usage/) | Remaining quota per subscription (Claude, agy, Codex) and the harness/model to launch for each stage. |

## Layout

```text
skills/                      # this repo (the library itself)
??? <skill-name>/
?   ??? SKILL.md             # required: frontmatter (name, description) + instructions
?   ??? scripts/ templates/ references/ commands/   # optional
?   ??? local/               # created by the skill's setup, gitignored (*/local/)
??? .gitignore
??? README.md
```

The folder name equals the `name` in the SKILL.md frontmatter.

## Install

Clone once per machine, then link each skill into the harnesses you use. After linking, run the `onboarding` skill so the agent can finish its own setup. Link skill by skill, never the whole directory: the harness folders also hold skills managed by other tools.

```bash
git clone git@github.com:luchesigui/skills.git ~/Projects/skills   # or https://github.com/luchesigui/skills.git

~/Projects/skills/gerenciar-skills/scripts/skills-link --dry-run   # shows what it would link
~/Projects/skills/gerenciar-skills/scripts/skills-link             # links every skill into the default harness folders
```

Default targets: `~/.claude/skills`, `~/.agents/skills` (Codex and others), `~/.gemini/skills` (Antigravity). Pass `--target <dir>` to choose others. An existing real folder with the same name is never replaced; the script reports it.

If a skill ships slash commands in `commands/`, `skills-link` also links `*.md` into `~/.claude/commands/` (Claude Code) and `*.toml` into `~/.gemini/commands/` (Gemini CLI / agy). It creates those directories when the parent harness folder already exists. You can also link one by hand:

```bash
mkdir -p ~/.claude/commands ~/.gemini/commands
ln -s ~/Projects/skills/herdr-gateway/commands/close-workspace.md ~/.claude/commands/close-workspace.md
ln -s ~/Projects/skills/herdr-gateway/commands/close-workspace.toml ~/.gemini/commands/close-workspace.toml
```

Then run each skill's setup the first time you use it (for example `/review-pr setup`). That writes the skill's `local/` folder.

## Sync

- Pull often: `git pull --rebase` (the `gerenciar-skills` skill and `gerenciar-skills/scripts/skills-status` show where you stand).
- Push when you change a skill. Commit only skill files; `*/local/` is ignored on purpose.
- On conflict, stop and resolve it deliberately (see `gerenciar-skills`). Never force-push.
- `gerenciar-skills/scripts/skills-sync` does one sync: `git pull --rebase --autostash origin main`, then links new skills and removes broken links left by renamed skills (`skills-link --prune`). On conflict it aborts the rebase, logs and notifies; it never commits, pushes or resolves anything. `--dry-run` shows what it would pull. Log: `~/.local/state/skills-sync.log`.
- `gerenciar-skills/scripts/skills-install-job` schedules `skills-sync` weekly, Thursday 10:00 America/Sao_Paulo (machine local time): a launchd agent on macOS, a systemd user timer on Linux/WSL, or a crontab line when systemd is not available. Run it with `--dry-run` first; `--uninstall` removes the job.

## Adding a skill

1. Create `<name>/SKILL.md` with `name` and `description` frontmatter.
2. Keep it generic. Put machine or person specific data in `<name>/local/` created by a setup step, and ship only `templates/*.example.*`.
3. Run `gerenciar-skills/scripts/skills-link`, test in a harness, then commit and push.
