# onboarding config (example)

Copy to `local/config.md` (gitignored) and fill in. The setup in SKILL.md does this.

## Notes

- notes_vault: /path/to/your/notes
- notes_skill: documentar-trabalho
- indexer:                    # optional: how the vault is indexed, and how often
- language: pt-BR
- timezone: America/Sao_Paulo

## Hosts

Which machine runs coding agents and Herdr, and any routing rules (for example a work laptop used only for one job). Leave blank if this machine is the only one.

- coding_host:                # role of the machine where Herdr Core and the coding harnesses run
- herdr_app_host:             # machine the user watches; often the same as coding_host
- host_restrictions:          # optional bullets, for example "personal work stays on the coding host"

## Harness

Optional overrides if this machine does not use the defaults in SKILL.md.

- rules_file:                 # absolute path to the permanent rules file, if not the harness default
- skills_link_target:         # extra --target for skills-link, if any
