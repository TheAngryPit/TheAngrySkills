---
name: theangrypit-goal-authoring
description: "Use when asked to draft, revise or audit a long-running Codex /goal prompt with observable completion criteria, permission boundaries and a stop rule. Skip direct requests to do the task."
---

# Goal Authoring

Write a goal the next session can finish without guessing what the user meant. A request to draft a goal does not start it.

Find the target the user actually uses, the last verified state and the failure to reproduce. Preserve earlier decisions unless the user changed them. Give one counterexample to success. For a failed scheduled export, a manual export in another profile can pass while the real job remains broken.

Keep related steps together when they share an outcome, scope and proof. Split at a change in authority, data access, billing or independent ownership. A later approval should pause only the affected action. Do not invent a release, migration or new environment.

## Copyable goal

```markdown
# Goal
[Who needs what observable result, on which installation or artifact?]

## Starting point and limits
[Verified facts, unresolved assumptions, authorized actions, exclusions and pending decisions.]

## Work and proof
1. [Reproduce the original failure on the target. Identify a control.]
2. [Make the smallest authorized change. Protect unique data and define recovery.]
3. [Repeat the original action and control. Verify persistence or rollback where relevant.]

## Done when
[Required observations and evidence. Name a plausible false positive and how to exclude it.]

## Stop rule
[Resolve independent work. If blocked, record the attempted action, observed failure, preserved state and smallest missing input.]
```

For a document, replace runtime checks with the reader’s decision and the primary source for each consequential claim. For a live repair, verify the existing installation. For a release, test the actual delivered version. A green build alone cannot prove any of these outcomes.

Reuse the project’s existing record for progress. Mark every criterion verified, blocked or untested with its evidence. Return the ready-to-paste goal. If it needs a separate file, keep the full instructions in one authorized location and point the short goal there.
