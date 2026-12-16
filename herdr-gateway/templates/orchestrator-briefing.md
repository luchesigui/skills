# Briefing: <space name>

Follow the `herdr-orchestrator` skill. This file is your whole starting context.

## Request
<what the user asked, in their words, plus the gateway's 1-3 line understanding>

## Where things are
- Context folder: <ctx_dir>
- Context note: <note path> (Resume block at the top)
- Result file: <ctx_dir>/result.md (you own it from now on)
- Herdr config: <path to herdr-gateway/local/config.md>
- Working repo or folder for the work itself: <path, if any>

## Return
- Gateway: <name> (it reads result.md; the user talks to it)
- notify_command: <command to run after each result.md update, or "none">
- auto_execute_after_spike: <false unless the user released it>
- routing_difficulty: <ordinary by default; very_difficult only when the work is unusually hard>

## Known constraints
- <deadlines, things the user said not to do, repos that are read-only>
- Forbidden without the user's explicit OK: posting to GitHub, committing in someone else's repo, pushing, deploying, deleting data, sending messages in the user's name.
