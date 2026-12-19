---
name: model-routing-preset-builder
description: "Use when the operator explicitly wants to customise the GPT-only or OpenClaw subscription model-capability-router policy."
---

# Native Routing Policy Builder

Before any mutation, produce a read-only diff for the selected edition and target: show current and proposed model and effort per affected role, including inherited values and explicit bindings. Track runtime, billing and fallback privately; the preview reports their presence without echoing their contents. Use the installed router’s selected edition and its applicable preset mapping; do not substitute another edition’s presets. Mark unavailable values unknown, preserve explicit bindings as overrides and do not propose changing them unless specifically requested. A recommendation or diff does not itself authorize a configuration change.

From the skill directory, for a read-only preview use `python3 scripts/preview.py --edition gpt-only --policy <installed-router>/references/pstack-role-presets.json --preset equilibrado --snapshot <snapshot.json>`. For OpenClaw subscription tasks use `--edition openclaw-subscriptions --policy <installed-router>/references/openclaw-subscriptions.md` without a preset. Inspect the selected policy and follow [preview input and limits](references/preview.md); the tool cannot verify live settings.

Compare the effective settings first. If the requested roles already resolve
to the intended routes, report that and leave the configuration alone.
For an approved change, save the previous values and which keys were
inherited. Recheck the diff afterwards. A second pass should propose no
changes. Rollback must restore inheritance as well as explicit values.

Read the installed `model-capability-router` as the single baseline. Select
its GPT-only or OpenClaw subscription edition before changing model choices.
The OpenClaw edition is defined in `references/openclaw-subscriptions.md`
inside that router; use its task table and subscription-route checks instead
of imposing the GPT-only palette. Preserve all existing explicit bindings.

Read model IDs and effort from the selected task table. Use the router's
`references/routing-20261212.md` for current costs, context and credit checks.
Map Home, other stations, specialist sessions and supervised children
separately. Record model, effort, runtime, permitted fallback order and billing
route for each. Keep GPT-only within its palette. In OpenClaw check whether
Grok is selectable without adding a cross-provider fallback. Separate
subscription access from an opt-in, capped API route.

Do not revive retired schema-3 presets, mandatory coordinator topology or
resolver scripts.

For GPT-only pstack role-aware choices, the router's
`references/pstack-role-presets.json` is the only preset mapping. Change that
source only when the operator asks for a durable shared-policy change. Keep a
selected role-aware preset separate from pstack's global budget options; do not
apply one global effort over its per-role recommendations. Equilibrado is the
default only for a new setup with no existing role choices.

1. Read the operator's requested changes and current native model/effort
   availability for each relevant channel. Preserve explicit selections.
2. Change only the requested profile choices or task boundaries. Keep task
   ownership, permissions, proof and compute selection separate.
3. For this operator, use the selected edition's palette when the exact native
   channel supports it. Luna Max is available when justified, not an Ultra mode
   or a new paid route. Terra capability and effort/cost/latency evidence is in
   the router's `references/gpt61-terra-20261028.md`; the prior Fable comparison is in
   `references/gpt62-20261117.md`. Older launch notes are historical evidence.
   API token prices do not prove lower subscription consumption or cost per
   completed outcome.
4. Author changes in the normal TheAngrySkills source repository when requested
   as a durable shared policy. Do not create a competing Workbench install.
5. Validate identifiers and effort support against the current channel; check
   that the policy has no mandatory ladder, task creation or selected-main
   override, and adds no speculative cache retention, keepalive prompts or
   polling loops. Report unavailable options rather than inventing support.
6. Install published changes with `npx skills` from the normal source and verify
   canonical paths and lockfile provenance for each authorised host/profile.

For a requested deployment, preview the diff, preserve the prior settings,
then test a fresh isolated turn without a model override. Check the effective
model and runtime, including any fallback. Verify existing Home sessions
separately. Leave active work intact. Check a denied or exhausted credit
route offline before enabling it. Distinguish tests from live usage.

Return the chosen profiles, actual source/version, validation evidence and
remaining gaps. Do not add topology machinery or modify native permissions.
