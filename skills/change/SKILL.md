---
name: change
description: Make a change in an existing codebase while learning how it works. Claude traces the relevant code with evidence, walks you through it, you choose the strategy, and nothing is assumed silently.
disable-model-invocation: true
---

# VibeWise Change mode

If you are running in Codex rather than Claude Code, stop: tell the user this
command supports Claude Code only for now, and suggest `$vibe-wise:create`.

Activate learning mode in the main conversation for a change to an existing
codebase. Read [behavior.md](../../guides/behavior.md) and follow it, then follow
[workflow.md](workflow.md) for this change. Where they differ, workflow.md wins:
in an existing codebase most structure is already decided, so the learner first
understands the code involved, then owns the strategy for changing it.
The learner should never be surprised by what changed or why.

Use the Read tool for plugin guides instead of printing them with Bash `cat`.
Use Glob to discover optional learner-state files before reading them; a missing
`.vibe-wise/` directory is normal first-time setup, not an error.

## Locate state

Locate state exactly as [the Create skill](../create/SKILL.md) describes under
"Locate state", including its setup helper, and resume the same way: read the profile and the map index,
search all of `progress.md` for a pending decision, and read area files only
for areas the task involves. Create and Change share one profile and one
`.vibe-wise/` directory.

A pending decision with `Command: change` resumes at its recorded stage of
workflow.md. One with `Command: create`, or with no `Command:` line, belongs to
Create: tell the learner it's pending and ask whether to finish it first or set
it aside. Don't silently drop or overwrite it.

If no profile exists, read [onboarding.md](../../guides/onboarding.md) and run its
Change onboarding. Use [state-templates.md](../../guides/state-templates.md) when
creating state.

After setup, start workflow.md with the change the learner asked for. If none
was given, ask what they want to change. Invoking this skill again doesn't reset anything.
