# Grow, outcomes, and author mannerisms

After the user reacts to a review (drops, rewrites, adds comments) or asks to calibrate:

1. Measure outcomes first: run `hooks.outcomes` when configured; otherwise, if `docs.mode != "none"`, run `python3 -I <SKILL_DIR>/scripts/outcomes.py`.
2. Read `outcomes.json` when available, relevant `<STATE_DIR>/past-reviews.md` entries, and `<STATE_DIR>/repos/<slug>.md`. Use feedback plus verified PR evidence to distinguish reusable lessons from one-offs. A posted comment shows what the reviewer chose to raise; verify the behavior before making it a check.
3. Propose updates before writing:
   - Dropped comment: scoped exception under “Not worth raising” when the rationale recurs.
   - Rewritten comment: adjust `<STATE_DIR>/voice.md`.
   - Confirmed miss, useful peer finding, or incorrect Devil's Advocate dismissal: propose/update a “Learned checks” entry with trigger, verification, and source. Keep one-offs in history. A single case can justify a check when the consequence is clear and the mechanism can recur.
   - Keep calibration local. Change shared briefs only when asked and the lesson generalizes.
   - Author mannerism: when enabled and a concrete recurring review behavior emerged, `propose` mode asks approval for an exact factual, PR-cited note; on approval use `authors.py add-note`. `auto` records it and mentions it. Never make personal judgments or quote these notes in PR comments. In unattended `propose` mode, do not prompt or edit authors; note it in `## Notes` if documenting.
4. Append a one-line calibration/source summary to `<STATE_DIR>/past-reviews.md`. Apply confirmed profile entries when their trigger matches; findings still require current-head evidence and the usual gate.

Ask before removing or reversing an existing rule. Recheck-specific observation details remain in [recheck.md](../recheck.md).
