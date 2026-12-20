---
name: theangry-contribution-writing
description: "Draft and revise upstream issues, PR descriptions, umbrella plans, review replies and ownership comments in an evidence-led contribution style. Includes Git attribution guidance before push, PR wording and review replies. Use when preparing or improving these artifacts, not for ordinary progress reports."
metadata:
  version: "0.4.7"
  derived_from: "Hermes upstream-contribution-writing 0.1.4"
---

# TheAngry Contribution Writing

For incoming reports and reviews, follow the repository’s maintainer guide or use `theangry-maintainer` if installed. This guide owns GitHub identity and the body of any issue or fix PR we write.

Give the maintainer a concrete option to review. Start with the problem someone ran into. Recommend the smallest change you can defend, explain why you prefer it and show how to tell whether it works. If the cause is unknown, contribute the next test that would narrow it down. Omit private project context.

When implementation is in scope, check existing work and repository rules, then try the fix and bring back evidence without waiting for general feedback. Respect prior decisions and required approvals. Ask only about the choice that still needs a maintainer. A writing request authorizes a draft. It makes no commitment to implement, publish or take ownership.

Before returning a draft, check each claim against the request, diff or observed result. Preserve the subject, scope, counts and conditions. Two file paths do not establish two documents. Remove unsupported details, even plausible ones. Label hypotheses and proposed tests.

Read [GitHub identity](references/github-identity.md) before drafting GitHub issues, PRs or comments and before pushing commits. For a PR, check for an existing one on this head first. Use a title that states the outcome in the repository’s own style. When editing an existing body, preserve other contributors’ text and required disclosures.

## Before drafting any issue or PR

Use the destination form when supplied. Otherwise fill the matching template below. Read [editorial structure](references/editorial-structure.md) for evidence and examples. Preserve each literal `##` heading in order. Even a private, short or body-only draft uses that structure. Return clean Markdown. Leave out drafting notes, word counts and language tips.

Check the final Markdown from this skill directory. In a read-only shell pipe the safely quoted body without a temporary file. For example, with the body in a shell variable, use `printf '%s\n' "$body" | python3 -B scripts/check_draft.py bug --unknown-cause`. Choose `bug`, `feature`, `pr` or `umbrella` and reserve the flag for an unknown bug cause. Pass only the body, without a title, wrapper or chat commentary. Correct failures before delivery. When execution is unavailable compare the actual headings to the skeleton manually. A destination form overrides this check. Do not apply it to comments. Check facts and [identity](references/github-identity.md) separately.

### Bug report

Use these Markdown headings in order. With an unknown cause replace `## Suggested fix` with `## Next check`. Propose the check yourself. Say what each possible result would tell the maintainer. Omit Impact when it would repeat the failure.

```markdown
## Summary
[Trigger → failure → user consequence.]

## Reproduction
[Version and environment. Minimal numbered steps. Vary one condition as a control.]

## Expected
[Result and the contract behind it.]

## Actual
[Observed result. Smallest redacted output or trace.]

## Impact
[Who is affected, known workaround and its limits.]

## Suggested fix
[Proposed change and regression check, or the test that separates possible causes.]
```

### Pull request

Make the implementation easy to challenge. Show the choice you made, the alternative it avoids and the result a reviewer can reproduce.

```markdown
## What Problem This Solves
[What failed on the exact input supplied? Keep the scope of the observation. Link the issue when available.]

## User Impact
[Before → after. What still works?]

## Why This Change Was Made
[Explain why you chose this approach, describe the tradeoff, credit prior work and isolate any remaining decision.]

## Evidence
[Baseline → patched result on the same input. Control, revision and untested boundary.]
```

### Feature request

Show the route you would take and what would make you change course. When a dependency must ship first, identify the release condition.

```markdown
## Summary
[What should become possible, for whom and when?]

## Problem to solve
[What works today? Where does the real workflow stop? Link the current contract.]

## Proposed solution
[Show why you prefer the smallest useful change and the behavior it preserves.]

## Alternatives considered
[Best current workaround and the specific reason it falls short.]

## Impact
[Who benefits and what they can do differently.]

## Evidence/examples
[Concrete input → expected result, plus a case that must stay unchanged. Label proposed tests.]

## Implementation intent
[Link a prototype or describe the first check. State any actual offer. If a decision remains, give your recommendation and the specific tradeoff.]
```

### Dependent work

For an umbrella with separately mergeable changes, use this instead of a single implementation proposal.

```markdown
## Outcome
[What users can do when the last dependency ships.]

## Work in order
- [ ] [Owner and link] — [deliverable and check that unlocks the next step]

## Done when
[End-to-end check and any excluded scope.]
```

## Existing work and follow-up

Search for the same failure and inspect the active head and base before proposing another PR. Prefer helping the current author. For dependent changes, link the prerequisite, release order, compatibility window and separate proof. If a design was declined, identify what has changed before reopening it. Verify the original failure on the current base before claiming a replacement fixed it. Closing, assigning or posting requires authorization.

For replies, answer the concrete question first. Link the change or measured result, name what remains open and credit the person who identified it. Distinguish a local patch, a merged fix and an available release. Keep private security reports out of public threads.

Adapted from the Hermes-authored upstream-contribution-writing 0.1.4 workflow. The [editorial guide](references/editorial-structure.md) identifies public examples and the source of the PR headings.
