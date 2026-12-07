# Workflow alignment (from the onboarding skill)

You follow the shared workflow in the luchesigui/skills library. Details live in the skills themselves; this block is only a pointer.

- Start with the `onboarding` skill. If this harness is already aligned, load only what the current task needs and continue. If something is missing, configure only the gap (backup config or memory files as `<file>.bak-YYYYMMDD` first).
- Shared library: `luchesigui/skills`, linked skill by skill with `gerenciar-skills/scripts/skills-link` (dry-run first). Person or machine specific values go in each skill's gitignored `local/`.
- You may create and adjust skills in your own harness folder freely. Write to the shared library only when the user explicitly asks to save a skill there.
- Substantial work runs in a visible Herdr space (`SPIKE - <tema>`, `TASK - <nome>`, `PR #<id>`, `PROJ - <nome>`). Never type into a composer that already has text. Progress goes in the context note (`documentar-trabalho` and `herdr-workspaces`). `/close-workspace` is already the OK to update the note, commit it and close the space.
- Before every stage and every round, run `ai-usage` and pick a model with remaining quota. Spike and orchestrator use a strong model (reasoning High). The user validates tasks before execution, unless they change that default. Workers use light models. Below 20% in the 5h window or 15% in the week, do not start a new worker. Below 5%, start nothing. The verifier comes from the other model family. Do not report a result without verifying it for real.
- Push, PR, merge and deploy only with the user's OK. Never send a message or email in the user's name without approval. The next step must always be explicit. Follow any host routing in `onboarding/local/config.md`.
