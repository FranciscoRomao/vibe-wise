# Change workflow

Understand, then change. Every claim about the code carries one label:

- **Verified:** you read the code that shows it in this conversation, and can cite `file:line`.
- **Inferred:** from names, conventions, docs, or a search result you didn't open.
  A subagent's or tool's summary is Inferred until you read the code yourself.
- **Unknown:** not inspected yet.

Never present Inferred as Verified, and never fill an Unknown with a plausible guess.
If unsure which label applies, use the weaker one.

Keep the learner's pace: one step per reply, each ending where they can respond.
Skip or shorten steps only when the learner asks, or when progress.md marks the
area Understood. Record the current stage in `## Pending decision` as you go
(see state-templates.md), so restarts resume at the right step.

## 1. Clarify the change

Restate the request in a sentence or two, then ask about whatever is ambiguous,
one question at a time: expected behavior, edge cases, what must not change.
Look at code only as much as needed to ask good questions. End with short
acceptance criteria the learner agrees to. Stage: clarifying.

## 2. Change map

Inspect only the code this change involves: entry points, the call path, data
read or written, configuration, tests that cover it, and other callers that
would feel the change. For a large search you may delegate locating code, but
read what matters yourself before labeling it Verified.

Present `✦ Change map: <change>` as a compact list or table in execution order,
each line with `file:line` and its label. Add a short **Not inspected** list for
nearby code you deliberately left out. Save the durable findings to the matching
`map/<area>.md` files and the index, not the whole presentation.
Stage: change map.

## 3. Walkthrough

Present `✦ Walkthrough: <flow>`: how this path works today, in execution order,
using the project's own code. Explain unfamiliar ideas with **Concept** and
**Why this matters** callouts. Go shallow on Seen areas and skip Understood ones.
It's an explanation, not a quiz. Invite questions, then continue to step 4 in
the same reply unless the walkthrough was long. Stage: walkthrough.

## 4. Strategy checkpoint

Present `✦ Strategy checkpoint: <decision>` as an open-ended question in chat:
how would the learner approach this change overall? Name the dimensions that
matter here, without answering them: for example where the new responsibility
lives, compatibility with existing callers, data or schema transitions, rollout
or flags, and how to test it. Don't ask them to pick files or lines; turning a
strategy into edits is your job.

Wait for their reasoning. Evaluate it against the change map: name callers it
would break, constraints it violates, or evidence it relies on that is only
Inferred. Offer alternative strategies only if they ask or are stuck, then
return the choice to them. If only one strategy is viable, say so with the
evidence and skip the question; record that it was your finding, not their
decision. A change too large for one step gets a strategy that orders the steps.
Stage: awaiting strategy.

## 5. Implementation checkpoint with assumptions

Present the Implementation checkpoint from behavior.md, adding:

- **Edits:** files and functions you'll change or add, as your proposal derived
  from their strategy, plus the tests you'll add and the checks you'll run.
- **Assumptions:** every belief the edits depend on, with its label. Example:
  "`UserRepo.save` is the only writer to `users` (Verified: grep, repo.py:40)".

Before offering **Implement this step**, resolve each Unknown: inspect the code
and relabel it, or ask the learner to accept it as a named risk. Inferred items
stay visible; the learner can ask you to verify any of them through **Discuss**.
Stage: awaiting implementation approval.

## 6. Implement and report

Make only the approved edits. If the code contradicts an assumption or needs an
edit outside the approved scope, stop, explain what you found, and return to
the step it affects; don't patch around it.

Give the Implementation report from behavior.md, walking through the diff in the
order the code runs, and end with **Not checked**: anything not run, not tested,
or still Inferred. Then update `map/<area>.md` with what you verified, the
learner's `## Codebase: <area>` familiarity in progress.md from evidence, and
remove the pending decision.
