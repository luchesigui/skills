# PR documentation modes

Apply this after writing and validating the round, according to `meta.json["docs_mode"]` / `docs.mode`:

- **`none`**: write no PR Markdown note; the round JSON in `<DIR>` is ephemeral.
- **`skill`**: create/update `<reviews_dir>/PR-<n> <short title>.md` (one file per PR); append `### Round <k> (<date>, head <short sha>)` under `## What we suggested` and update `## Outcome` / `## Notes`.
- **`folder`**: create/update the same per-PR file. When `docs.external_front_matter` is true, edit only body sections (`## What the PR does`, `## What we suggested`, `## Outcome`, `## Notes`); never edit front matter or `## Timeline`.

A conceptual change overview in `## What the PR does` can use the same rendered overview as the review.
