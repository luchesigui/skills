## Author preflight (before opening or updating a PR)

For authoring, run only this check, then return to the existing PR creation workflow. No review agents, review rounds or new templates.

1. Confirm repository, base and intended head. Look for an existing PR on that branch. Read the applicable template and retain its headings, comments and checklist order. For updates, preserve the author's unrelated content.
2. Inspect `git status --short`, staged and unstaged changes, untracked paths and the full committed `git diff <base>...<head>`. Verify the remote head before publication. Flag missing intended work, unrelated commits and unpushed differences separately. Never silently stage or discard anything.
3. Match every title and body claim to evidence in that diff or a verified result for that revision. Leave unrun checks unchecked. Distinguish local checks from CI. A clean working tree is not evidence of passing tests.
4. Return the proposed text and any blockers. Stop on unresolved scope, missing evidence for a required claim, ambiguous destination or a moved head. Recheck after corrections. Only the publishing workflow may push or create/update a PR with explicit approval; verify the remote result afterward.

