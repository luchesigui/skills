# documentar-trabalho config (example)

Copy to `local/config.md` (gitignored) and fill in. The setup in SKILL.md does this interactively.

## Vault
- vault_root: /path/to/your/notes
- versioned: true            # commit locally after writing, never push
- index_file: Index.md       # optional; rows list the folders below
- reindex_command:           # optional, for example a search indexer
- validator_command:         # optional
- language: pt-BR
- timezone: America/Sao_Paulo
- filename_forbidden: '/ \ : * ? " < > |'   # plus '#' if Obsidian reads headings from links

## Format
- note_format: plain         # plain | frontmatter
- frontmatter_keys: [type, title, description, tags, status, date, generated, related]
- links: markdown            # markdown (relative) | wikilink

## Folder map
| Kind of note | Folder (under vault_root) | Filename pattern | Owner |
|---|---|---|---|
| Spike | Spikes/ | spike-<slug>.md | documentar-trabalho |
| Task | Tasks/ | <id> <short title>.md | <ticket skill or documentar-trabalho> |
| PR review | PR Reviews/ | PR-<n> <short title>.md | <PR review skill or documentar-trabalho> |
| Daily / meeting | Meetings/ | YYYY-MM-DD <title>.md | <meeting sync skill or documentar-trabalho> |
| Project / topic | Projects/<topic>/ | <title>.md | documentar-trabalho |

## Integrations (other skills that own notes)
- tickets: <skill name or none>
- pr_reviews: <skill name or none>
- meetings: <skill name or none>
