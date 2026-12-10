# herdr-gateway config (example)

Copy to `local/config.md` (gitignored) and fill in. The setup in SKILL.md does this interactively. `herdr-orchestrator` reads this same file (its path goes in each briefing).

## Hosts
- coding_host: <machine where Herdr Core / hc and the coding harnesses run>
- coding_host_access: <how a gateway reaches it: local shell, or an SSH command>
- herdr_app_host: <machine where herdr-app runs, the one the user watches>
- herdr_app_command: herdr-app
- herdr_app_core_machine: <the --machine value herdr-app uses for the coding host>

## Binaries and paths (on the coding host)
- hc: /path/to/hc
- claude: /path/to/claude
- agy: /path/to/agy
- codex: /path/to/codex
- ai_usage: /path/to/skills/ai-usage/scripts/ai-usage   # or `ai-usage` if linked onto PATH
- ai_usage_hc_cwd: /path/to/work                         # cwd for the throwaway hc terminal (env AI_USAGE_HC_CWD)
- default_cwd: /path/to/work
- path_prefix: <optional PATH export to prepend before hc commands>

## Notes
- follow_documentar_trabalho_config: true   # reuse that skill's vault and folder map
- task_depends_field: depends_on            # Portuguese vaults may use depende_de

## Gateways
Each gateway that may open spaces. `notify_command` is optional: the orchestrator runs it after updating result.md, with the context folder as its last argument. Without it, the gateway polls with `scripts/await-result`.

- name: <gateway name, for example Hermes>
  notify_command: <command, or none>

## Workspace kinds
Your own kinds; the skill defines none. The gateway picks one per request, and asks when none or several fit. Each kind may be limited to one gateway with `gateway:`.

- kind: <name>
  when: <what kind of request it covers>
  name: <space name pattern, for example "<PREFIX> - <topic>">
  folder: <context folder pattern under default_cwd, kebab-case>
  gateway: <optional: only for this gateway>

## Fixed spaces
Long-lived spaces that must not be duplicated or changed unless the user asks.

- <space name>

## Flow defaults
- auto_execute_after_spike_default: false   # human gate after a spike; change only when the user says so
