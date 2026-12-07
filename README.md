# skills

A personal, shared library of agent skills. Each top-level folder is one skill (`<name>/SKILL.md` plus optional scripts, templates and references). Skills are meant to be generic: anything specific to a person, company or machine is created by the skill's own setup in a gitignored `local/` folder and is never committed.

New agents start with the `onboarding` skill: it checks the current setup, configures only what is missing, and otherwise just loads what the task needs.

## Skills

| Skill | What it does |
|---|---|
| [`onboarding`](onboarding/) | Entry point for any agent: checks the current setup, configures only what is missing, and otherwise just loads what the task needs. |
| [`review-pr`](review-pr/) | Evidence-based GitHub pull request review with parallel specialist agents, deterministic gating and your own voice. |
| [`documentar-trabalho`](documentar-trabalho/) | Decides how much to write down about a piece of work and updates the right note in your notes vault. |
| [`gerenciar-skills`](gerenciar-skills/) | Manages this library: list skills, check sync status, add or update a skill, push, resolve conflicts. |
| [`herdr-workspaces`](herdr-workspaces/) | One Herdr space per context (spike, task, PR or project), with coding agents in tabs and progress in the context note. `/close-workspace` pauses or finishes a space. |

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

Default targets: `~/.claude/skills`, `~/.agents/skills` (Codex and others), `~/.gemini/config/skills` (Antigravity). Pass `--target <dir>` to choose others. An existing real folder with the same name is never replaced; the script reports it.

If a skill ships slash commands in `commands/`, `skills-link` also links `*.md` into `~/.claude/commands/` (Claude Code) and `*.toml` into `~/.gemini/commands/` (Gemini CLI / agy). It creates those directories when the parent harness folder already exists. You can also link one by hand:

```bash
mkdir -p ~/.claude/commands ~/.gemini/commands
ln -s ~/Projects/skills/herdr-workspaces/commands/close-workspace.md ~/.claude/commands/close-workspace.md
ln -s ~/Projects/skills/herdr-workspaces/commands/close-workspace.toml ~/.gemini/commands/close-workspace.toml
```

Then run each skill's setup the first time you use it (for example `/review-pr setup`). That writes the skill's `local/` folder.

## Sync

- Pull often: `git pull --rebase` (the `gerenciar-skills` skill and `scripts/skills-status` show where you stand).
- Push when you change a skill. Commit only skill files; `*/local/` is ignored on purpose.
- On conflict, stop and resolve it deliberately (see `gerenciar-skills`). Never force-push.
- `gerenciar-skills/scripts/skills-sync` does one sync: `git pull --rebase --autostash origin main`, then links new skills. On conflict it aborts the rebase, logs and notifies; it never commits, pushes or resolves anything. `--dry-run` shows what it would pull. Log: `~/.local/state/skills-sync.log`.
- `gerenciar-skills/scripts/skills-install-job` schedules `skills-sync` weekly, Thursday 10:00 America/Sao_Paulo (machine local time): a launchd agent on macOS, a systemd user timer on Linux/WSL, or a crontab line when systemd is not available. Run it with `--dry-run` first; `--uninstall` removes the job.

## Adding a skill

1. Create `<name>/SKILL.md` with `name` and `description` frontmatter.
2. Keep it generic. Put machine or person specific data in `<name>/local/` created by a setup step, and ship only `templates/*.example.*`.
3. Run `gerenciar-skills/scripts/skills-link`, test in a harness, then commit and push.
