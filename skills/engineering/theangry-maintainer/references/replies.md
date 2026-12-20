# Replies people can act on

Use the thread's language and the repository's form. The blocks below show the body. Apply the account guidance separately. Report only confirmed states. A PR under review may already have approvals. Passing CI tells you nothing about approval or merge. Leave unknowns out. Replace placeholders before posting.

## Incoming issue

```markdown
Thanks @[reporter]. [Specific detail] helped me reproduce [failure] on [version].
[What the comparison ruled out or what still fails.] [Patch, test or linked next step.]
```

When a detail really is missing, make it cheap to provide.

```markdown
I tried [steps] on [build]. I got [result]. Does [one condition] change it for you?
[How to check safely and what to redact.]
```

## Existing work or a different decision

```markdown
[Link] tracks the same [trigger and outcome]. Your [new evidence] adds [distinction].
[I carried that evidence there / what remains separate and why.]
```

```markdown
We need [constraint] because [effect]. That rules out [proposal].
[Supported way to get the outcome, or what evidence would change the decision.]
```

## PR from a report

Add this to the destination's problem and verification sections. Keep the report, the proposed solution and any reused patch distinguishable.

```markdown
@[reporter] found [failure] in #[issue]. [Why it happens, if proven.]
[Change] keeps [working case] intact. [Original patch and what survived, if applicable.]

[Failing case before and after.] [Control and material untested boundary.]
[Fixes or Refs] #[issue]
```

## Review

```markdown
[Location or scenario] still [observable consequence] when [condition].
Could we [smallest change]? [Specific regression test or expected outcome.]
```

Use a comment for advice. Request changes for a blocking defect. If taking the fix yourself, say which part and preserve the author's ownership. On the next revision, recheck the original concern before resolving it.

```markdown
I checked [case] at [head]. [Result and important unchanged behavior.]
[Optional non-blocking suggestion, clearly labelled.]
```

A small, obvious change may need only the approval action. Never claim a test you did not run.

## Close the loop

Synthetic example after a partial fix and a verified follow-up.

```markdown
Thanks @nora for trying the same file with sync disabled. That ruled out the server.
#84 fixed the empty export on main in `a31f0cb`. Version 2.4 still has the bug.
I moved the duplicate filename case and your example to #86. No need to file it again.
```

When the fix ships, link the first verified release containing it. If two failures share only a symptom, keep them distinct.
