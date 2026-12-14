---
name: gerenciar-skills
description: Manages the shared skills library (the git repo luchesigui/skills, cloned on each machine). Lists the skills in the repo, shows this machine's sync status, links skills into the harnesses, adds or updates a skill, pushes, and walks through conflicts. Use for "quais skills eu tenho", "sincroniza as skills", "adiciona ou atualiza a skill X", "manda essa skill pro repo", or when a sync job warns about a conflict or uncommitted changes.
---

# Gerenciar skills

## When to use
List, sync, link, add, update, or push skills in `luchesigui/skills`, or handle sync conflicts.

## When NOT to use
Do not use for third-party harness skills or private profile setup.

## Workflow
Locate the repo, check status or dry-run links, apply only approved changes and stop for separate commit and push approval.

## Output and limits
Reports repo status or updated links; missing repos or conflicts halt for input, and it never force-pushes or commits `local/`.

The library is a git repo with a **flat layout**: each skill is a top-level folder `<name>/` containing `SKILL.md`. There is no `skills/` wrapper. Harnesses on this machine see the skills through one symlink per skill, created by `scripts/skills-link`. Each skill keeps machine or person specific state in its own gitignored `local/` folder (`*/local/`).

`<SKILL_DIR>` is the directory containing this `SKILL.md`; the repo root is its parent. Resolve every `scripts/` command below relative to `<SKILL_DIR>`, not the repo root.

## 0. Find the repo
In order: env `SKILLS_REPO`; the parent of `<SKILL_DIR>` after resolving symlinks (`readlink -f`); `~/Projects/skills`; `~/Dev/skills`; `/home/box/agent-data/skills-repo`. Confirm with `git -C <dir> remote get-url origin` (it must end in `luchesigui/skills.git`). If not found, stop and tell the user. Never clone without being asked.

## 1. List
- `scripts/skills-status --list` prints each skill folder with its `description` first sentence.
- Also tell the user which skills on this machine are **not** in the repo (real folders in `~/.claude/skills`, `~/.agents/skills`, `~/.gemini/skills`), ignoring `synced`, `.system`, `.trash`, and links that point outside the repo. Do not propose migrating anything unless asked.

## 2. Sync status
Run `scripts/skills-status`. It does a `git fetch`, then reports: branch, ahead/behind, dirty files, a rebase in progress, broken links into the repo, skills that are in the repo but not linked here, and the last sync log line if a sync job exists. Summarize in at most 5 lines: up to date, behind N, ahead N, dirty, conflict.

## 3. Link skills into the harnesses
`scripts/skills-link --dry-run` first, then without the flag after the user agrees. It links each repo skill into `~/.claude/skills`, `~/.agents/skills` and `~/.gemini/skills` (use `--target <dir>` to change). If a skill has a `commands/` folder, it also links `*.md` into `~/.claude/commands/` and `*.toml` into `~/.gemini/commands/`, and creates those directories when the parent harness folder already exists. `--target` only changes skill destinations. It never replaces a real folder or a link that points elsewhere; it reports them. `--prune` also removes broken links whose target was inside the library (a skill or command that was renamed or deleted). Do not edit harness folders by hand.

## 3b. Sync job
`scripts/skills-sync` pulls the library and links new skills. A scheduled job runs it weekly, Thursday 10:00 America/Sao_Paulo (the machine's local time, so the machine must be set to that time zone).
- What it does: takes a lock, `git fetch`, then `git pull --rebase --autostash origin main`, then `scripts/skills-link --prune` (links new skills, removes broken library links). It **never commits and never pushes**; local commits ahead of origin are only logged.
- When it stops (exit 1, notification and log line starting with `AVISO`): a rebase in progress, conflict markers in the tree, a branch other than `main`, or a pull that conflicts. On conflict it runs `git rebase --abort` and, if the autostash could not be reapplied, logs which stash holds the local changes. It never resolves anything; go to "Conflicts".
- A failed fetch (network, credential) is only logged; it exits 0 and retries on the next weekly run; run `scripts/skills-sync` by hand to sync sooner.
- Log: `${XDG_STATE_HOME:-~/.local/state}/skills-sync.log`, one line per event. `scripts/skills-status` prints the last line.
- `scripts/skills-sync --dry-run` fetches and shows what it would pull (log and diff stat) without changing anything.
- Install the job with `scripts/skills-install-job --dry-run` first, then without the flag after the user agrees. macOS: launchd agent in `~/Library/LaunchAgents`. Linux/WSL: systemd user timer in `~/.config/systemd/user`, or a weekly crontab line (`0 10 * * 4`) when `systemctl --user` is not available. Remove with `--uninstall`. Templates live in `templates/launchd/` and `templates/systemd/`.

## 4. Add a skill
Before adding or updating logic, find its owner. Link to a specific section or reference relative to the real skill directory. State the inputs, the result to return and what to do if the owner is unavailable. Read only that section; a handoff does not authorize the owner's other actions. Keep shared methods free of callbacks to the invoking workflow. Check links from the repository and installed paths, and test a combined request for duplicate work or side effects.

First compare responsibilities, not just names. Extend the existing owner when two skills would answer the same request. For a genuinely new skill:

1. Name in `[a-z0-9-]`, equal to the frontmatter `name`. Check it does not already exist in the repo or in a harness folder on this machine; if it does, ask.
2. Create `<name>/SKILL.md` with `name` and `description` (what it does and when to use it). Include `When to use`, `When NOT to use` (route near misses), `Workflow` and `Output and limits` (failure cases and approval boundaries). Give a concrete example when format matters. Add `scripts/`, `templates/` or `references/` as needed.
3. **The skill must be generic.** No company, client, PR, person, meeting, machine specific path or secret. Anything specific is created by the skill's setup in `<name>/local/` (gitignored) and the shape ships as `templates/*.example.*`. It must work without `local/` (or run its setup).
4. Follow section 3, including the dry run and approval. Verify each installed `SKILL.md` with `test installed -ef source` and check discovery in a fresh session of the requested harness. Testing a scratch copy does not install it. Follow the approval gates in section 6.

## 5. Update a skill
Apply the ownership and handoff checks in section 4 before editing.
Edit it in the repo (or through the symlink, which is the same file). Do not edit mirrored copies (a Windows mirror, or `workflows/` on a bot box); edit the repo and re-sync. Then "Push".

## 6. Push
**Always show the diff and get the user's OK before committing and before pushing.**
1. `git -C <repo> status` and `git diff`. Confirm nothing from a `local/` folder or any secret is staged.
2. Audit the staged diff for anything company, person or machine specific (company names, internal hosts, work e-mail addresses, tokens). If found, stop and report.
3. Commit with a clear message, `git pull --rebase`, then `git push`. Stage explicit paths, never `git add -A` blindly.
4. Never `push --force` and never rewrite pushed history.

## 7. Conflicts
Signs: the sync job warned, `git status` shows a rebase in progress, or `git pull --rebase` failed.
1. Do not resolve silently. Run `git status` and `git diff --name-only --diff-filter=U`.
2. If the user does not want to resolve now: `git rebase --abort`. Local commits are kept.
3. To resolve: show both versions per file, propose the merge, get OK, `git add <file>`, `git rebase --continue`, then "Push".
4. A dirty tree, or local changes left in a stash by the sync job (`git stash list`): show the diff and ask whether to commit and push, `git stash`, or discard. Discard only with explicit OK.

## 8. Rules
- Every external action (push, creating or renaming a repo, credentials, harness config, launchd/systemd/routine) needs the user's OK.
- Do not touch skills that are not in the repo (third-party installs, a `synced/` folder, a harness's bundled `.system`, app skills).
- When in doubt, report and stop.
