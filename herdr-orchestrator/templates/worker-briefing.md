# Task <task-id>: <one-sentence outcome>

You are a worker. Do only this task. Do not load other skills, do not read the context note, do not change anything outside the scope below.

## Goal
<one sentence>

## Decisions already made
- <name, signature, library, approach, edge-case behavior; nothing left to choose>

## Context you need
<the exact snippets, types and line ranges; or precise paths like src/a.ts:40-75>

## Scope
- May read: <paths>
- May change: <paths, ideally at most 3>
- Must not: commit, push, install dependencies, edit files outside the list, refactor beyond the goal

## Done when
- `<command>` → <expected result>
- <second check, if any>

## When you finish (or get stuck)
Write `tasks/<task-id>-report.md`:
- What changed (files and a one-line summary each)
- The output of each done-when check
- Doubts or anything you could not do

If something in this briefing is wrong or missing, stop and write that in the report instead of guessing.
