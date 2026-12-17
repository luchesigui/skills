# Shared round finalization

For full, shallow, and recheck rounds, follow this sequence:

1. Write `meta.json["round_path"]` with `python3 -I` and `json.dump`. Include every required top-level field shown below, the real harness session id, valid agent names, and `is_self_pr: meta["is_self_pr"]`. Keep only `STANDS`/`DEFENSIBLE` findings; code-anchored findings need `code_context` (1–2 neutral sentences) and a `hunk` filled by `--fill-hunks`.
2. For `review` rounds, run `python3 -I <SKILL_DIR>/scripts/gate.py <round_path> --diff <DIR>/pr.diff --head <DIR>/head --validate-round --candidate-gate <DIR>/gate.json --fill-hunks`. `recheck` and `blocked` rounds do not require `--candidate-gate`; `--allow-legacy` is only for validating historical round files. Fix FAIL/schema errors and rerun until green. Only then record the actual printed tally in `gate`; omit it or leave it unset until validation passes. Never write `gate: {}` or `gate: ""`.
3. Remove the worktree: `git -C <repo_dir> worktree remove <DIR>/head`.
4. Document according to [docs.md](docs.md).
5. Interactive only: run `hooks.post_review` if set, substituting `{pr}`, `{gh_repo}`, `{session_id}`, and `{round_path}`. Unattended runs skip the hook.

## Completed review round example

This clean example shows the full standard shape. Replace its PR metadata and digest with facts from the reviewed PR; keep the session as the real harness session id. `summary` is a 2–3 sentence factual change digest for round comparison. `review_summary` is the separate GitHub posting draft: use a concise clean verdict or summarize comments when findings exist.

```json
{
  "pr": 123,
  "gh_repo": "owner/name",
  "round": 1,
  "kind": "review",
  "date": "2026-12-17",
  "head": "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0",
  "session": "550e8400-e29b-41d4-a716-446655440000",
  "short": "Add account preferences panel",
  "is_self_pr": false,
  "summary": "Adds an account preferences panel with controls for notification settings. The panel loads and saves preferences through the account settings API.",
  "review_summary": "Looks good to me. I found no actionable issues in this review.",
  "agents": {
    "design": "skipped (no matching frame)",
    "reuse": "native/sonnet low",
    "general": "native/sonnet low",
    "claim": "native/sonnet low"
  },
  "not_verified": [],
  "findings": [],
  "gate": "0 checked, 0 pass, 0 fail, 0 schema errors"
}
```

## Round variants

- **Self-PR (`is_self_pr: true`)**: omit `review_summary` or set it to `""`; there is no posting draft.
- **Blocked unattended failure**: include a non-empty `"blocked": "<reason>"` and `"findings": []`. `review_summary` may be omitted or empty.
- **Shallow (`small_diff_eligible`)**: set `"agents": {"inline": "orchestrator (small diff)", "design": "skipped (shallow)"}` (or clearly name `"inline (small diff)"`).
- **Recheck**: set `"kind": "recheck"`, include `"recheck"` metadata, a non-empty `"verdict"`, and `"unverified": []` when there are no unverified items.
