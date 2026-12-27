# Claude subscription edition

Automated consumers use v2 exact IDs. Keep aliases for explicit interactive choices. Check subscription billing, transport, effort and tools before dispatch. Record the observed model separately. An unknown model remains unverified.

| Profile | Model | Effort | Use |
|---|---|---|---|
| Principal session, judgment and design | `opus` | `xhigh` | Own the decision, the plan and the final verification. |
| Difficult execution and review | `opus` | `high` | Bounded work with a named acceptance check. |
| Routine execution | `sonnet` | `high` | Implementation and sweeps with a clear scope; drop to `medium` for simple edits. |
| Simple edits and lookups | `sonnet` | `medium` | Changes whose result one check confirms. |
| Near-mechanical work | `haiku` | `high` | Formatting, extraction and other work with a deterministic check. |
| Explicit top model | `fable` | `high` | Only when the operator names it for the task; never selected automatically, never a fallback. |

Use this edition when the work runs on a Claude subscription in Claude Code
or another Claude harness. It covers only Claude models; cross-vendor lanes
belong to the edition of the subscription that serves them.

The `ladder` in `routing-profiles.json` is the machine-readable form a host
reads: each rung lists the Claude models that may carry it, default first,
and `effort` gives each rung's starting effort. A model listed under
`explicit_only` runs only when the operator names it for the task. It is
never placed on a rung, never chosen as a fallback and never picked by a
budget or a judge.

These profiles leave the operator's selected main model and effort, and
any fixed specialist binding, as they are.

For a live routing or skill regression turn, the test model is `haiku` at `high`, pinned for the test only.
