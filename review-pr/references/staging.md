# Staging and posting

Only act when the user explicitly asks.

- **Stage** (`scripts/stage.py <n>`): creates a pending review from the validated round; only the user sees it until they edit and submit it in GitHub's Files changed tab.
- **Post** (`scripts/stage.py <n> --post`): submits immediately as a public `COMMENT` review. Use only when the user says “post”; never approve or request changes.
- Both refuse replies in existing threads and findings without a file/line; the user posts those manually or skips them. Both refuse while a pending review already exists; if asked to post, offer to submit that pending review instead.
- Tell the user which comments need pasted images (comment link + image path). Images can be added to a pending staged review; after posting, edit the published comment.
- Re-check `headRefOid` immediately before acting (`stage.py` refuses a moved head unless `--allow-moved-head`; prefer recheck). Before patching an existing comment, back up its old body to `<DIR>`.
- A one-line comment cannot become multi-line (delete and repost only if no replies). An empty `suggestion` block deletes the anchored lines.
