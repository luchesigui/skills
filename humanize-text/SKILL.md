---
name: humanize-text
description: Draft messages from facts or edit text in English or Brazilian Portuguese to sound like its author. Use for “humanize this”, “less corporate”, “deixa mais natural” or “tira a cara de IA”.
---

# Edit for voice

## When to use
Draft a reply from supplied facts or revise existing prose in English or Brazilian Portuguese. Triggers include “draft a message” and “escreve uma resposta”.

## When NOT to use
Use `tldr` for compression and `review-pr` for evidence checks and review-specific voice. This skill does not send messages.

## Workflow
For edits, use the supplied text, named file or clearly identified draft. If ambiguous, ask which one. For “shorter and in my voice”, apply [compression](../tldr/SKILL.md#compression) once to the source, then edit the digest against the original and recheck the length. Return one draft. If compression is unavailable, flag the unmet request rather than silently dropping it.

Choose the input mode and identify the reader. Verify the final message against the original facts.

- **Draft:** Start from the supplied facts, audience, channel and desired outcome. Ask only if a missing detail changes the meaning. Give a chat recipient the ask up front; give an email reader enough context to act; anchor a thread reply to the point it answers. Never invent agreement, urgency, deadlines or promises.
- **Edit:** Keep the author's intent and use the existing draft as the source of truth.
- **Voice:** Prefer explicit directions, then a supplied sample, then an optional private `local/voice.md` beside this skill. Fall back to plain language. A profile may describe register, preferred phrases and channel conventions. Do not quote private examples, borrow facts from them or save new samples without permission.

Example brief: “Ask the team in chat whether we can test the flag in staging. No rollout agreed.” → “Can we test the flag in staging before deciding on a rollout?”

## Output and limits
Returns the edited draft or diff; ambiguous drafts or contradictions are flagged, and it never invents facts or publishes.

## Editing pass

1. Identify the reader and what the writer wants from them. Use a supplied writing sample for tone and rhythm, never as a source of facts. Follow explicit tone and language requests first. Otherwise keep the draft's language, level of formality and technical vocabulary.
2. Find the sentence the reader needs most. In a review, it might be a question about an edge case. In a status update, it might be the one check still missing. Start there if the opening adds nothing.
3. Replace abstract claims with what the draft actually says happened. Drop ceremonial openings and repeated conclusions. Keep courtesy that matters to the relationship. Check how the result would sound in conversation; leave good sentences alone.
4. In English, use contractions where the author would. In PT-BR, prefer everyday verbs over office jargon. Keep regional phrasing and familiar English technical terms when the author uses them. Don't manufacture slang, personal anecdotes or opinions.
5. Compare the message with the brief or original draft. Check who did what, when, where and with what certainty. A suggestion stays a suggestion. Distinguish prototypes from releases and internal workarounds from customer impact. Keep the meaning of negatives and conditions. Preserve quantities, quoted material, code, identifiers and link targets exactly. If the source contradicts itself, flag it rather than picking a side.

Return only the revised prose to the caller. Preserve its format and constraints.

## Delivery
Return the ready-to-use draft alone unless asked for commentary. If asked to edit a file, change only the requested prose and show the diff. Never send or publish a draft as part of editing it.

## Examples

“Following the completion of local testing, I would like to propose that we enable `fast_search` in staging.”
→ “Local testing is complete. Can we turn it on in staging?”

“Gostaria de informar que ainda não foi possível realizar a validação no celular.”
→ “Ainda não deu pra testar no celular.” (informal team chat)
