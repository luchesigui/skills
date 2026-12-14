# Explain a PR round

Read-only. Input: the round type, pinned revisions, available diffs and verification evidence. Return prose to the caller. Never start a review, create a round, post or change state from this reference.

- First review: use the pinned PR diff and head. Describe the change relative to the base.
- Later review: check that the baseline matches the previous completed review, especially after rebases or skipped rounds. Compare that head to the pinned head using `recheck-info.md` and `recheck.diff` or equivalent verified evidence. Exclude base-only churn. Distinguish replies from code changes.
- If a revision or comparison is unavailable, identify the gap and describe only the verified snapshot. A missing diff does not mean nothing changed.

Use [the explanation method](../../explain/SKILL.md#explanation-method) in one pass. If installed without `explain`, give a factual summary based on the evidence above. Keep the round digest to 2–3 sentences. For a requested walkthrough, expand one change at a time.

Example: “Clearing search now resets the page number before requesting results. Previously, keeping the old page could leave the list empty. Keyboard behavior wasn't tested.”
