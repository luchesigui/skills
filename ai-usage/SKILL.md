---
name: ai-usage
description: >-
  Reads how much quota each AI subscription has left (Claude, agy/Gemini,
  Codex/ChatGPT) on the coding host and suggests which harness and model
  runs each stage (spike, orchestrator, worker, verifier). Use before
  starting any coding agent, before each delegation round, or for "quanto
  de limite eu tenho", "which model has quota".
---

# ai-usage

## When to use
Check subscription quota and pick a harness or model before starting or delegating coding agents.

## When NOT to use
Do not use to launch sessions or manage spaces (`herdr-gateway`).

## Workflow
Run the `ai-usage` script on the coding host, then use its stage routing for the round.

## Output and limits
Outputs JSON quota percentages and launch commands; signed-out or stale providers are flagged, and it never prints credentials.

One command, one JSON. Readings cost 0 tokens and never print credentials.

```
<SKILL_DIR>/scripts/ai-usage --pretty      # optionally link onto PATH as ai-usage
```

`<SKILL_DIR>` is the directory containing this `SKILL.md`. Run it **on the coding host**, where the harnesses are logged in (from elsewhere, use the access method in the `herdr-gateway` config, for example SSH).

## Output
- `providers.<bucket>`: `logged_in`, `five_hour_remaining_pct`, `weekly_remaining_pct`, `reset_5h`, `reset_weekly`, `verified`, `notes`. Buckets: `claude`, `agy_gemini`, `agy_claude_gpt`, `codex` (plus detection-only `gemini_cli`, `cursor_agent`). `agy_claude_gpt` is read for information only and never enters the route.
- Regra de harness e modelo: o agy roda só modelos Gemini (`gemini-4-neon-high` forte, `gemini-4-hydrogen-medium` leve, `gemini-4-carbon-medium` reserva); modelos Anthropic rodam só pelo `claude` CLI (`claude --model opus --effort high` forte, `claude --model sonnet --effort medium` leve). Nunca rode modelos Anthropic pelo agy, nem modelos Gemini fora do agy.
- `route.stages.{spike,orchestrator,worker,verifier}`: `bucket`, `harness`, `model`, `effort` and a ready `launch` command. Start agents with that command; do not hand-pick slugs.
- `route.no_new_workers`, `route.no_work_at_all`, `route.notes`: what the thresholds blocked and why.

## Rules the script already applies
- Below 20% left in the 5h window or 15% in the week: no new worker in that bucket. Below 5%: nothing.
- Strong models (reasoning High) for spike, orchestrator and verifier; light models for workers. Codex has no separate light model, so it is a worker only when nothing else is free.
- The verifier comes from a different family than the workers: workers on Gemini (agy) get a verifier on the Claude CLI; workers on Claude get a verifier on agy with Gemini.

What you still decide: one reading per round, shared by that round's subtasks. If `logged_in` is `false` or `null`, treat the bucket as unavailable for critical work and say so.

## Caveats
- `codex` comes from the last `rate_limits` snapshot the Codex CLI wrote to `~/.codex/sessions`. It is only as fresh as the last Codex session; use in ChatGPT or Raycast after it does not show. `verified: false` means the snapshot is older than 30 minutes.
- agy over SSH on macOS cannot read the keychain; the script reruns it in a throwaway Herdr Core terminal. Details in [references/troubleshooting.md](references/troubleshooting.md), read only when a reading fails.
