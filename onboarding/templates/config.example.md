# onboarding config (example)

Copy to `local/config.md` (gitignored) and fill in. The setup in SKILL.md does this.

## Notes

Vault path, folder map, language and time zone live in `documentar-trabalho/local/config.md`. Hosts and binaries for Herdr live in `herdr-gateway/local/config.md`. Do not repeat them here.

## Hosts

Routing rules only (for example a work laptop used only for one job). Leave blank if this machine is the only one.

- host_restrictions:          # optional bullets, for example "personal work stays on the coding host"

## Harness

Optional overrides if this machine does not use the defaults in SKILL.md.

- rules_file:                 # absolute path to the permanent rules file, if not the harness default
- skills_link_target:         # extra --target for skills-link, if any
