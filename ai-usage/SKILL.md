---
name: ai-usage
description: >-
  Reads how much quota each AI subscription has left (Claude, agy/Gemini,
  Codex/ChatGPT) on the coding host and suggests which harness and model
  routes each role (orchestrator, worker, verifier). Use before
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
- `providers.<bucket>`: `logged_in`, `five_hour_remaining_pct`, `weekly_remaining_pct`, `reset_5h`, `reset_weekly`, `verified`, `notes`. Buckets: `claude`, `agy_gemini`, `codex`. The agy reading consumes only its Gemini usage group; Gemini CLI and Cursor Agent are not probed.
- Regra de harness e modelo: o agy roda só modelos Gemini (`gemini-4-neon-high` forte, `gemini-4-hydrogen-medium` leve, `gemini-4-carbon-medium` reserva); modelos Anthropic rodam só pelo `claude` CLI (`claude --model opus --effort high` forte, `claude --model sonnet --effort medium` leve). Nunca rode modelos Anthropic pelo agy, nem modelos Gemini fora do agy.
- `route.stages.{orchestrator,worker,worker_mechanical,verifier}`: `bucket`, `harness`, `model`, `effort` and a ready `launch` command. Spike planning is performed by the orchestrator in its same session; there is no separate spike route. `worker_mechanical` is an optional Hydrogen route for a narrowly specified mechanical task; it uses the same quota snapshot and is `null` when ineligible. `route.verifiers_by_worker_family` provides the cross-family verifier for the actual workers, including mechanical and fallback routes.
- Every role ranks eligible providers by the minimum remaining percentage across available 5h/weekly readings; role preferences break ties only. Ordinary ties: Neon, Astra, Opus. `very_difficult` ties: Astra, Neon, Opus. Workers use Sonnet Medium, Hydrogen Medium, or Astra Low; Sonnet wins general-worker ties, Hydrogen wins mechanical-worker ties. Unknown quota is excluded.
- `route.no_new_workers`, `route.no_work_at_all`, `route.notes`: what the thresholds blocked and why.

## Rules the script already applies
- Below 15% left in either available 5h or weekly window: no new worker in that bucket. Below 5%: nothing.
- Strong models for orchestrator and verifier; light models for workers. GPT-6.3-Astra as orchestrator always uses `medium` reasoning effort, including `very_difficult`; verifier routing is unchanged. Codex workers use GPT-6.3-Astra with literal `low` reasoning effort (supported in the local Codex model catalog). Verifiers use the highest-headroom eligible provider from a family other than the actual worker's.
- The verifier comes from a different family than the workers: workers on Gemini (agy) get a verifier on the Claude CLI; workers on Claude get a verifier on agy with Gemini.

What you still decide: one reading per round, shared by that round's subtasks. If `logged_in` is `false` or `null`, treat the bucket as unavailable for critical work and say so.

## Caveats
- `codex` prefers a live `account/rateLimits/read` from `codex app-server` when logged into the authenticated ChatGPT account; otherwise it falls back to the last CLI snapshot. Live readings are verified at query time; snapshot freshness remains limited to the last Codex CLI session.
- agy over SSH on macOS cannot read the keychain; the script reruns it in a throwaway Herdr Core terminal. Details in [references/troubleshooting.md](references/troubleshooting.md), read only when a reading fails.
