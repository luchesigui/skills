# ai-usage troubleshooting

Read only when a reading fails or looks wrong.

## agy says "Please sign in" over SSH (macOS)
An SSH login cannot open the macOS login keychain (`security show-keychain-info` answers "User interaction is not allowed"). `agy usage --json` then says "Please sign in" even when the account is logged in on the graphical session (verified 05/12/2026).

The script handles it: it reruns `agy usage --json` in a throwaway Herdr Core terminal (`hc run --bg --name ai-usage-agy --cwd <AI_USAGE_HC_CWD or home> --no-notify --no-parent -- .../agy usage --json`, then `hc wait`, `hc read --lines 400`, `hc kill`, `hc rm`). That terminal inherits the GUI session. Never reuse a space tab for this. Set `AI_USAGE_HC_CWD` to a safe working directory if home is not one.

Do not treat an SSH "Please sign in" alone as signed out, and do not try interactive login over SSH. The same limitation explains `docker pull` failures over SSH.

Claude does not need the trick: `claude -p "/usage" --output-format json --no-session-persistence` works over SSH.

## Windows or WSL
`security` and the `hc` GUI fallback do not apply. The script only sees harnesses logged in on that OS, which is not the coding host's quota. Run it on the coding host.

## Codex shows no data or old data
The script reads the last `rate_limits` event in `~/.codex/sessions/**/rollout-*.jsonl` (or `$CODEX_HOME`). No file means no Codex session ran on this machine yet: open one once. If the Codex CLI changes that format, the bucket shows a note and stays unknown instead of guessing.

The script prefers the live Codex app-server quota query when `codex login status` confirms a ChatGPT login. It uses newline-delimited JSON-RPC (`initialize`, `initialized`, `account/rateLimits/read`) and maps primary/secondary windows using their reported `windowDurationMins`, `usedPercent`, and `resetsAt`. If the live read times out, fails, or lacks usable window data, the existing rollout snapshot is used; an API-key login does not query ChatGPT subscription quota. Live values are marked verified only when returned by the authenticated app-server request.

The script returns `launch` commands; this list is only for debugging.
- agy: `gemini-4-neon-{low,medium,high,xhigh}`, `gemini-4-hydrogen-{...}`, `gemini-4-carbon-{low,medium,high}` (reserve, same Gemini bucket). Use only these Gemini slugs. Slugs already include the effort; prefer the full slug over slug + `--effort`.
- O agy também lista slugs Claude, mas eles não são usados: modelos Anthropic rodam só pelo `claude` CLI. Nunca rode modelos Anthropic pelo agy, nem modelos Gemini fora do agy.
- Claude Code: `--model` accepts `opus`, `sonnet`, `fable` or a full name (`claude-opus-5-5`); `--effort` low|medium|high|xhigh|max.
- Codex: the model comes from `model = "..."` in `~/.codex/config.toml`; effort via `-c model_reasoning_effort="..."`.
