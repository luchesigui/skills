# herdr-workspaces config (example)

Copy to `local/config.md` (gitignored) and fill in. The setup in SKILL.md does this interactively.

## Hosts
- coding_host: <name of the machine where Herdr Core / hc runs>
- coding_host_access: <how to reach it from here, for example a local shell or an SSH command>
- herdr_app_host: <name of the machine where herdr-app runs, the one the user watches>
- herdr_app_command: herdr-app
- herdr_app_core_machine: <the --machine value herdr-app uses for the coding host>
- herdr_app_notes: herdr-app commands need a live session on herdr_app_host; never launch herdr-app with no arguments, because that brings the window to the front

## Binaries and paths (on the coding host)
- hc: /path/to/hc
- claude: /path/to/claude
- agy: /path/to/agy
- default_cwd: /path/to/work
- path_prefix: <optional PATH export to prepend before hc commands>

## Notes
- vault_root: /path/to/your/notes
- follow_documentar_trabalho_config: true   # if true, reuse that skill's vault and folder map
- language: pt-BR
- timezone: America/Sao_Paulo

## Folder patterns (under default_cwd, unless follow_documentar_trabalho_config covers them)
- spike: spikes/spike-<slug>
- task: tasks/<slug>
- pr: prs/pr-<id>
- project: projects/<slug>

## Naming overrides (optional)
Per-agent overrides of the generic `TASK - <nome>` default. Each override applies only in the case it describes. Example:

- agent: <agent name>
  when: tasks that come from a work board
  pattern: BOARD #<n>

## Fixed spaces
Long-lived spaces that must not be duplicated or changed unless the user asks.

- <space name>
