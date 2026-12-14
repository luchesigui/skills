---
name: explain
description: Walk through code, a diff, a PR round or a concept in short steps. Use for “walk me through this”, “what changed since last review?” or “me explica passo a passo”.
---

# Explain one change at a time

## When to use
Use for understanding behavior or learning how a mechanism works. Match the user's language and technical level.

## When NOT to use
Use `review-pr` to judge correctness, `discuss` to challenge a plan, or `tldr` to shorten an existing answer without investigation.

## Workflow
For PR rounds, read only [round comparison](../review-pr/references/round-summary.md) and return its explanation. Do not load review modes or start a review. If the reference is missing, report that limitation and explain only the supplied snapshot. For other requests, use the method below directly.

## Explanation method
1. Identify the question and the source. For code, trace the relevant path from input to visible outcome. For a diff, verify both revisions. For a concept, choose a small example and label assumptions.
2. Start with what the reader would observe. Show one causal link at a time, anchored to a symbol or location. Separate verified behavior, inferred intent and anything not tested. If only a snapshot is available, describe it without claiming a change.
3. In interactive mode, pause after one idea and offer a concrete next step. Follow the reader's questions instead of restarting the tour. When asked for a complete answer, deliver it without pauses.

## Output and limits
Prefer a short paragraph per idea. Use the smallest example that shows the effect. Do not edit files, post feedback, invent motives, give an approval verdict or mark tests as passed without evidence.

## Example
“Why does Back restore the filters?” → “The search reads the selected filters from the URL. Back restores the old URL, so the next render picks up the previous selection. Want to trace where Apply writes the URL?”
