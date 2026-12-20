# GPT-only edition

| Profile | Model | Effort | Use |
|---|---|---|---|
| Daily work, coordination and focused research | `gpt-6.3-astra` | `medium` | Preserve useful context across follow-ups. |
| Difficult decisions and complex integration | `gpt-6.3-astra` | `high` | Own the decision, review the actual diff and verify the outcome. |
| Exceptional reasoning | `gpt-6.3-astra` | `xhigh` | Use when deeper reasoning materially changes a difficult decision. |
| General worker | `gpt-6.1-terra` | `medium` | Define the scope and acceptance check. Leave scope changes to the coordinator. |
| Visual detection and identification | `gpt-6.1-terra` | `low` | Locate or identify elements in an image when additional reasoning does not improve the required result. |
| Visual interpretation | `gpt-6.1-terra` | `medium` | Interpret images, charts, drawings and screenshots. |
| Demanding visual extraction | `gpt-6.1-terra` | `high` | Difficult OCR, structured fields, text localization and demanding counting. |
| Multistep computer use | `gpt-6.1-terra` | `high` | Complete desktop or browser operations with several steps and verify the resulting state; use `xhigh` when the quality gain justifies the added cost and wait. |
| Professional work with tools | `gpt-6.1-terra` | `high` | Starting point for tool-based work with documents, spreadsheets, forms and applications that produces a verifiable deliverable. |
| Exceptional Terra execution | `gpt-6.1-terra` | `max` | Use when demonstrated quality gains justify the additional consumption and latency; not a habitual default. |
| Bounded subtask | `gpt-6-luna` | `high` | Narrow, well-specified work with clear ownership and acceptance checks. |
| Complex engineering | `gpt-6.1-terra` | `high` | Implementation or transformation with a concrete outcome and verification. |
| Routine checks | `gpt-6-luna` | `medium` | Verify a concrete result. |

Use Terra when operating applications or interpreting visual evidence is
central. Use Luna for mechanical work. Return ambiguous requirements and
integration risks to Astra. Keep tests proportional to the observed behavior.

A workflow involving a screenshot does not by itself require Astra. Select
effort for the particular workload and the required accuracy, cost and latency;
do not apply one effort to every Terra task or infer that more reasoning always
improves the result. These profiles do not override a fixed specialist binding
or the operator's selected main model and effort.


Sol requires explicit selection. This edition supports GPT-6.3 Astra, GPT-6 Luna, GPT-6.2 Sol and
GPT-6.1 Terra. It does not recommend GPT-6 Sol, GPT-5.x or another provider.
An explicit operator selection outside this palette remains authoritative;
report the difference rather than silently rewriting it.

See the [December comparison](routing-20261212.md). The selected efforts remain workload recommendations, not a
claim that every higher setting is better.

## GPT-only selection guidance

For a live routing or skill regression turn, the test model is GPT-6 Luna Medium. Never retry on Astra.

Start main agents and coordinators on GPT-6.3 Astra medium at standard speed.
Use high for difficult decisions. For unbound workers use GPT-6.1 Terra medium,
high for complex engineering. Use GPT-6 Luna medium for simple checks and high
for interpretive triage. Keep Sol opt-in. Preserve fixed bindings.
Use the [cost and context guide](routing-20261212.md) when
choosing a runtime, comparing completed work or evaluating API credits.
OpenClaw adds subscription choices, including Grok for grounded research
and independent review. A recommendation grants no access or spending.

Importance alone does not justify XHigh.

Use an Astra → Sol → Luna sequence only when explicitly selected and coordination materially helps the outcome. A read-only task can still need Astra. Patch size alone does not prove that Luna suits autonomous systems administration.

Luna Max is available when justified by the work; it requires no repeated
approval merely for that effort. Choose effort for the workload; higher effort does not guarantee better results.
GPT-6 supports cache-preserving effort updates through its documented mechanism;
do not assume every client uses it or that cache is shared across models or tasks.
For the Terra workload and effort tradeoffs behind these profiles, consult
[gpt61-terra-20261028.md](gpt61-terra-20261028.md).
The GPT-6.1 Sol launch evidence is in
[gpt61-sol-20260929.md](gpt61-sol-20260929.md). The
historical GPT-6 evidence remains in
[gpt6-20260922.md](gpt6-20260922.md). These profiles do
not authorise new spending routes, external actions or additional access. Astra
Max and Ultra are outside the habitual GPT-only palette. Other supported models remain
available when selected by the operator or bound to a specialist.
Honour explicit selections and fixed bindings, including those outside this
palette.

For GPT-only pstack's three role-aware presets, use the single canonical mapping in
[pstack-role-presets.json](pstack-role-presets.json).
Equilibrado is the default for unbound roles in a new setup with no existing
role choices. Economia, Equilibrado and Power preserve explicit model/effort
choices, panel lists, aliases, named specialists and the operator's selected
main model/effort. Show a preserved binding that differs from a preset as an
explicit override. If a requested model or effort is unavailable on its
channel, keep it unchanged and mark it as needing a choice. Select either a
role-aware preset or one upstream global budget; never apply the global effort
target over a role-aware preset.

The OpenClaw edition does not rewrite these GPT-only pstack presets. Select
its task-specific roles directly; preserve existing preset and specialist bindings.
