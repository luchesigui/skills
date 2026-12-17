# Shared round finalization

For full, shallow, and recheck rounds, follow this sequence:

1. Write `meta.json["round_path"]` with `python3 -I` and `json.dump`. Keep only `STANDS`/`DEFENSIBLE` in `findings[]`; include the real harness session id, valid agent names, required schema fields, `code_context` for code-anchored findings (1–2 neutral sentences describing the snippet and intent), and `is_self_pr: meta["is_self_pr"]`. Recheck rounds also include `kind: "recheck"`, `recheck`, and `verdict`; put unverified items in `unverified[]`.
2. Run `python3 -I <SKILL_DIR>/scripts/gate.py <round_path> --diff <DIR>/pr.diff --head <DIR>/head --validate-round --fill-hunks`. Fix FAIL/schema errors, rerun until green, and record the tally in `gate`.
3. Remove the worktree: `git -C <repo_dir> worktree remove <DIR>/head`.
4. Document according to [docs.md](docs.md).
5. Interactive only: run `hooks.post_review` if set, substituting `{pr}`, `{gh_repo}`, `{session_id}`, and `{round_path}`. Unattended runs skip the hook.
