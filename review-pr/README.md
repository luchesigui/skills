# `/review-pr` — Evidence-Based Pull Request Reviews

A portable review skill for Claude Code, Codex, and Antigravity. It produces evidence-backed, low-noise reviews in your voice, using parallel specialist checks, deterministic diff/head validation, and a Devil’s Advocate pass. Reviews are read-only by default; staging or posting requires an explicit request.

## Install

Requirements: Python 3.9+, `git`, authenticated GitHub CLI (`gh`), and a supported harness.

Clone the skills library and link the `review-pr` directory into the harness you use:

```bash
git clone https://github.com/luchesigui/skills.git ~/Projects/skills
ln -s ~/Projects/skills/review-pr ~/.claude/skills/review-pr
ln -s ~/Projects/skills/review-pr ~/.agents/skills/review-pr       # Codex
ln -s ~/Projects/skills/review-pr ~/.gemini/skills/review-pr       # Antigravity
```

Then run `/review-pr setup`. Setup selects providers/models, issue tracker, documentation mode, and voice. Run `/review-pr doctor` to check the configuration.

## Commands

| Request | Action |
|---|---|
| `/review-pr 123` or PR URL | Full review; may use shallow mode for eligible small diffs |
| `/review-pr shallow 123` | Inline review without external agents |
| `/review-pr recheck 123` | Verify prior review threads against the updated PR |
| `/review-pr stage 123` | Create a pending review for you to inspect and submit |
| `/review-pr post 123` | Publish a `COMMENT` review immediately; explicit opt-in only |
| `/review-pr grow` | Calibrate voice, project checks, and author notes from outcomes |
| `/review-pr authors` | List tracked author notes |
| `/review-pr setup`, `/review-pr models`, `/review-pr doctor` | Configure or inspect settings and health |

The terminal model picker is `python3 -I scripts/models.py --pick` from the skill directory; `python3 -I scripts/models.py --list` shows settings. `python3 -I scripts/stage.py 123 --dry-run` previews staging.

## State and documentation

Personal configuration, voice, author notes, repo profiles, and reviews live in git-ignored `local/` by default. Set `REVIEW_PR_HOME` to use another state directory. Choose PR documentation mode `none`, `skill`, or `folder`; `folder` supports externally managed front matter.

## Pointers

- [Skill workflow and safeguards](SKILL.md)
- [Setup and configuration](setup.md)
- [Agent briefs](agents.md)
- [Recheck workflow](recheck.md)
- [Author preflight](references/author-preflight.md)
- [Documentation modes](references/docs.md)
- [Voice guide](templates/voice.example.md)
- [Harness instructions](harness/)
