---
name: model-capability-router
description: "Use when the operator asks for model or reasoning-effort routing with any of its editions (GPT-only, OpenClaw subscriptions or Claude subscription), including a standing request, or before running live skill and workflow regression tests."
---

# Model Capability Routing

For skill activation, routing and workflow regression tests, run deterministic checks first. If a live turn is needed, pin the selected edition's live-test model and effort for the test only, with no model fallback. Never inherit the main agent's model or retry on a stronger one. If the test model cannot be pinned, stop the live test and report the gap. Verify the actual model before counting the result. Leave normal work and agent defaults unchanged.

For a requested Grok Build test only, run `python3 scripts/check-routing-profiles.py --print-verification grok-build` from this skill. It reuses the shared subscription candidate. Require a signed-in Grok subscription, supported effort and included usage. Stop on unknown billing, API credentials, unsupported settings or rerouting. This is never a fallback for another host.

Check the capability the task actually needs before ranking candidates.
For example, if the task requires listening to an interview, inspect the
session's audio tools. An image-capable model and a transcript cannot verify
how the speaker sounded. Report any missing capability alongside the route.

Use the host's native model, effort and agent selection. Respect the operator's
selected main model and effort; this skill does not switch an active task.
The edition profiles are policy recommendations. They do not establish the
current host configuration or model selected by a running task; check those
separately before describing them as configured. Choose the execution
arrangement before a delegated worker's model.
Authorization to delegate alone does not require consulting this router.

When this policy is used inside T3 Code, read the conditional
[T3 transport mapping](references/t3-runtime.md) before dispatch. It maps
existing role choices to host capabilities; it does not replace the native
Codex policy or authorize another model, provider or spending route.

## Profile policy validation

`references/routing-profiles.json` supplies the three edition tables and preserves the existing Codex and OpenClaw authoring preset projections. These projections differ; do not treat either as a live setting or overwrite an explicit binding. Run `python3 scripts/check-routing-profiles.py` to check the packaged tables. Use `--preset PATH --variant codex` or `--variant openclaw-authoring` to compare an existing preset read-only; `--print-preset --variant ...` outputs the selected projection. `--write` updates documentation tables only. Check actual channel support, permissions and billing separately.

### Subscription routes for hosts

Run `python3 scripts/check-routing-profiles.py --target DIR --print-contract` on the installed skill. The default edition is `gpt-only`. Use `--edition openclaw-subscriptions` for approved cross-provider candidates or `--edition claude-subscription` for the Claude ladder. Choose the edition of the inference call even when another provider runs the parent session.

Version 1 returns ordered candidates per purpose. Use `main` for the primary session, `delegation` for a bounded worker, `code` for implementation, `research` for focused investigation and `judgment` for difficult decisions. Map titles and simple labels to `utility`, interpretive classification to `triage`, extraction to `knowledge`, memory synthesis to `consolidation` and documentation edits to `maintenance`.

### Automatic work

Decide whether automatic work needs inference before choosing a model. Skip it for deterministic tests, file sync, automatic commits and verified idle checks. Preserve due work and recurring judgment. Route only the remaining judgment through the existing purpose.

Reserve `verification` for necessary live regression turns. Pin its single candidate and verify the actual result.

Each candidate names the provider, model, effort and required capabilities. Resolve the authorized subscription locally for the agent and data scope. Check actual model support, capability, quota and effort. Try the next authorized account on the same provider before a permitted alternate. Preserve explicit bindings. Never substitute an API key, cross a data boundary or select an explicit-only model automatically. Stop on unknown versions, purposes or unapproved routes. Record the purpose, policy revision, intended and actual provider, model, effort and reason for a switch or refusal without credentials or message contents.

## Execution arrangement

Keep small, tightly coupled work and immediate follow-ups with the agent that
already holds the relevant context. A cheaper worker model alone does not
justify a handoff. Batch related operations rather than delegating each one.

When the operator requests delegation, preserve that workflow for suitable
bounded work. Otherwise delegate when the benefit justifies briefing, startup,
coordination, verification and likely correction costs. Reuse a suitable worker
and its relevant context for related follow-ups, without assuming cache reuse.
Give it the context needed for its acceptance checks.

Parallelise independently executable packages with clear ownership when the
benefit outweighs duplicated context and integration costs. Sequence dependent
work. Faster completion and lower consumption are separate benefits.

Continue the current thread when its context remains useful. A fresh task suits
an independent objective; a full-history fork copies history rather than
providing a clean context.

Keep one visible task per coherent outcome. Use native subagents for useful,
bounded work inside that task. Create a separate user-owned task only on the
operator's explicit request, for an independent or durable outcome, a schedule,
or a required host/cloud boundary.

## Choose one edition

| Edition | Palette | When to use |
|---|---|---|
| [GPT-only](references/gpt-only.md) | GPT-6.3 Astra, GPT-6 Luna, GPT-6.2 Sol and GPT-6.1 Terra | Default for Codex/T3 and any explicit GPT-only request. |
| [OpenClaw subscriptions](references/openclaw-subscriptions.md) | GPT-6.3 Astra, GPT-6.2 Sol, Luna/Terra and Claude, Grok, Gemini Argon/Pro/Flash/Flash-Lite | Use in OpenClaw under the operator's standing request for this edition, or when explicitly selected. |
| [Claude subscription](references/claude-subscription.md) | Claude Opus, Sonnet and Haiku; Fable only when named | Use in Claude Code or another Claude harness on a Claude subscription. Hosts read its machine-readable `ladder`, `effort` and `explicit_only`. |

Read the selected edition before making a routing decision. Its role table
replaces the other editions' recommendations; shared execution, authority,
verification and specialist rules below still apply. No edition switches
the running agent or rewrites an explicit binding. When the edition is unclear,
retain an existing edition. Otherwise the host selects it: Claude Code or another
Claude harness on a Claude subscription uses the Claude subscription edition,
OpenClaw uses the OpenClaw subscriptions edition under the operator's standing
request (GPT-only without one), and Codex, T3 or an unknown host uses GPT-only. Keep every edition in
this one canonical skill so their shared rules and installation cannot drift.
An operator can also name one in ordinary language, for example "use
model-capability-router, Claude subscription".

Choose directly for the task; a direct bounded worker or the current agent is
enough when coordination does not materially help. There is no mandatory model ladder,
failed-attempt retry, coordinator stage, automatic planning/review delegation,
CLI resolver, receipt workflow or mandatory preset wrapper. Requested planning
or review delegation remains available when suitable. Importance alone does
not justify the highest effort. Choose effort for the workload; higher effort
does not guarantee better results. A recommendation grants no access or
spending. Honour explicit selections and fixed bindings, including those
outside an edition's palette.



## Changing selection during work

Keep the selected edition's recommendation (for example its coordination profile) and choose
task-specific overrides through the native surface that actually supports them.
Honor an explicit native effort selection, including low; this recommendation
does not require changing a home configuration or an active thread. In CLI,
`/model` changes model and
supported effort within a session. A task follow-up tool may expose model and
effort overrides; use them only when that tool supports the target. Do not
message the current task recursively to simulate self-switching. The current
agent cannot claim to change its own model without an exposed control and
confirmation. Use the existing bounded specialist delegation when suitable.
Changing `config.toml` sets a default, not proof that an active turn switched.

## Runtime and delegation

Before selecting compute, check the exact channel's current advertised models
and efforts. Current-task, native-subagent and user-owned-task support differ.
Do not invent unsupported capability, create a task to work around it, or
silently substitute. Report the gap and continue locally when the existing
selection can meet the proof bar; otherwise surface the specific decision
needed.

For permitted delegation, give bounded ownership, relevant context, expected
output and verification requirements. A differently modelled native worker
needs fresh or bounded context: full-history forks inherit the parent model.
Respect actual available slots; a concurrency ceiling is neither a target nor
permission to spawn.
Do not make specialists coordinators or enable recursive delegation implicitly.
The coordinator integrates and verifies the result.

Creating a user-owned task, forking, moving or archiving tasks still requires
the corresponding explicit user request. Routing grants no authority over
hosts, accounts, private data, credentials, publication or destructive actions.
Respect native approvals and refusals. Do not force feature flags.

Before accepting a delegated deliverable, check the requested elements against
the actual result and verification evidence. Concise reporting must not remove
required work or presentation quality. Correct omissions before delivery;
change the assignment or model when observed failures justify it.

## Cost and evidence

Compare the remaining whole task, including parent and worker input, output,
briefing, startup, coordination, verification and rework. Reusing a relevant
worker can save context transfer; cached input is possible, not guaranteed
across tasks, models or changed prefixes. Do not add speculative cache
retention, keepalive prompts or repetitive polling merely to preserve context
or show activity. Count reasoning and child usage once if a meter already
includes them. API token prices and benchmarks inform comparisons but do not
measure this account's Codex or provider subscription allowance or prove a routing saving. Use observed
account usage or a like-for-like native task comparison for such claims; state
when that evidence is unavailable. Keep changing prices and benchmark scores
out of durable profile rules. The [November benchmark refresh](references/benchmarks-20261106.md)
records current comparisons and their limitations. Subscription routing uses
the existing authorized provider account and its actual allowance, supported
models, effort controls and cooldowns. API prices are contextual evidence;
subscription access is not unlimited or proof that an API route is included.

## Installation and updates

The sole install source is `TheAngryPit/TheAngrySkills`, not Workbench.

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git -g -a codex -y -s model-capability-router
```

Use one canonical installed skill per OS user, shared by Codex profiles through
native discovery or links. A profile link is not a second independent version.
Keep source metadata pointed at the normal repository. `npx skills` records
update provenance; it does not provide an automatic update schedule. Inspect
the installed CLI's update/check behavior before using it as a read-only check.

## Native named-agent profiles

For the Codex plugins, use the matching profiles bundled in
`pstack-poteto-mode/agents/` for `pstack-no-comments` and `pstack-poteto-mode`.
Check that the worker can resolve the selected plugin before dispatch.
The installer below targets older cursor-prefixed installations only.
It does not register the plugin profiles.

- `assets/agents/comment-sicko.toml` is the named reviewer for
  `cursor-no-comments`.
- `assets/agents/poteto-agent.toml` is the named delegate for
  `cursor-poteto-mode` playbooks.

Keep these pstack specialist identities, ownership and verification contracts
when the profiles are used; model routing does not flatten named roles.

The assets are not loaded merely because this skill is installed. To make the
profiles selectable by a new Codex session, run the bundled checked installer
from this skill directory:

```bash
python3 scripts/check-native-agent-profiles.py \
  --install --installed-dir ~/.codex/agents
```

The bundled script travels with an individual skill installation; it does not
depend on the repository-level `scripts/` directory.

The command refuses to replace a differing existing profile unless
`--replace` is supplied explicitly. Run it again with only
`--installed-dir ~/.codex/agents` for a byte-for-byte check. A missing or changed profile returns `DRIFT` and exit code 1. Inspect the difference before replacing local work. This validates
distribution and configuration, not that a newly started session has loaded or
selected the profile; that must be checked by the host session.

## Additional Cursor source profiles

The profile assets also preserve Dylan, Advisor, compatibility review, continual-learning, plugin architecture, CI watching, and Thermos roles. `sources/cursor-plugins/agent-coverage.json` in the source repository records all 14 upstream agent mappings and their hashes. Source distribution is not installation or fresh-session loading. The existing checked installer above selects the two Pstack profiles; other assets remain separately selectable source profiles and must be explicitly installed and proven on the target host. Missing exact native types are reported, never claimed from these files alone.
