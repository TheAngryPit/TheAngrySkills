# Installing skills

The README covers the short path. This page holds the detail: how discovery works, how to pick skills, and notes for the skills that need more than one command.

## Pstack for Codex

Follow the [Pstack installation and migration guide](../PSTACK.md). The Codex marketplace carries both plugins. The individual catalog no longer ships cursor-prefixed copies.

## How discovery works

The Skills CLI (`npx skills`) groups this repo's skills by the plugin entries in [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json). That file lists every `SKILL.md` under `skills/`, mirrors included, and [`tests/test_claude_plugin_marketplace.py`](../tests/test_claude_plugin_marketplace.py) fails if the two drift apart. So a plain `--list` shows all 186 skills, and `--all` would install all of them.

You do not need `--full-depth`. It finds six more skills under [`sources/cursor-plugins/adapted-held/`](../sources/cursor-plugins/adapted-held/), which are held Cursor adaptations that are not admitted for install (see [`sources/cursor-plugins/README.md`](../sources/cursor-plugins/README.md)).

## Install discipline

Use this repo like a guided setup, not like a blind package install:

| Stage | Human action | Gate |
|---|---|---|
| Choose | Pick one skill, a nested pack, or a curated skillset | Do not install everything by default |
| Inspect | Read the skill description, scripts, and install path | Stop if it touches secrets, host state, hooks, or network access |
| Dry-run | Use `--list` first | Confirm the exact commands before applying |
| Install | Install the narrowest useful set | Prefer local/project scope unless global is intentional |
| Verify | Run the skill once on a low-risk task | Promote to daily workflow only after it behaves correctly |

Stage the procedure, show what will happen, confirm the risky step, then make the result durable.

## Picking skills by role

| Style | What it means | Examples |
|---|---|---|
| Operating core | Default agent discipline: checkpoints, proof, install hygiene | `proof-orchestrator`, `aegis-*` |
| Model routing | Build or apply portable model, effort, role, capability, and fallback policy | `model-routing-preset-builder`, `model-capability-router` |
| Engineering workflow | Skills that shape code work, docs, continuity, or skill quality | `continuity-handoff`, `skill-catalog-curator`, `theangry-ai-code-audit`, `docs-skill-builder` |
| Design/operator | Skills for visual tooling and creative execution | `adobe-illustrator-operator`, `penpot-mcp-operator` |
| Curated mirrors | External skills kept source-prefixed or naturally namespaced so several packs can coexist | `openclaw-*`, `emil-*`, `taste-*`, `vercel-agent-*`, `marketing-*`, `hyperframes*` |

Category rules live in [`skill-categories.md`](skill-categories.md). Mirror families are described in [`mirrors.md`](mirrors.md).

## Notes for specific skills

### Model routing

`model-capability-router` applies the operator's recommended model and effort palette. It has three editions in one skill: GPT-only, OpenClaw subscriptions and Claude subscription. The current palette is written in the skill itself ([`skills/core/model-capability-router/`](../skills/core/model-capability-router/)).

- An explicit model selection is preserved. The recommendation does not change a home configuration or an active thread.
- Choose directly for the task. Use one visible task per coherent outcome and native subagents for useful bounded work.
- User-owned tasks need an explicit request and are for independent or durable outcomes, schedules, or distinct host or cloud boundaries.
- There is no mandatory escalation ladder, resolver or coordinator stage. Respect the selected main model and live channel availability.
- The optional `model-routing-preset-builder` customises this same policy; it is not a second runtime.
- Both skills are installed only from this repository, never from Workbench.

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git -g -a codex -y -s model-capability-router -s model-routing-preset-builder
```

### Continuity handoff

`continuity-handoff` writes a durable packet under `.traverse/continuity/`, moves work between primary and secondary profiles without forking a bloated transcript, and performs one bounded recall against the exact recorded source. Creating a packet never commits, archives, deletes, or changes the source task.

### OpenClaw PR and custom-build validation

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --skill openclaw-custom-build-validation
```

Ask your agent to validate a specific PR head, compose an ordered patch stack, or refresh a custom build onto a chosen upstream commit. The skill ([`SKILL.md`](../skills/engineering/openclaw-custom-build-validation/SKILL.md)) records the exact candidate, uses OpenClaw Manager (`ocm`) for local test environments, and uses `openclaw-crabbox` when remote reproduction adds useful evidence. Install that companion separately if you need remote testing.

You need Git, the candidate's build tools, and OCM for local validation. The bundled helpers use Node.js; source checks and approved PR comments use an authenticated GitHub CLI. Remote tests also need an authorized provider. Installing the skill does not install those tools or start any services.

Validation preserves the personal installation. Adoption, optional telemetry, and publishing comments need the user's authorization. Reports separate source inspection, automated tests, runtime checks, and human confirmation. This is a TheAngrySkills workflow, not an official OpenClaw release campaign.

The helpers have regression tests and a secrets scan. The complete OCM and Crabbox workflow has not yet been validated end to end, so a passing helper test is not evidence that a particular OpenClaw build works.

### OpenClaw core adaptations

[`skills/engineering/openclaw-core/`](../skills/engineering/openclaw-core/README.md) holds twelve adapted OpenClaw core workflows (Gateway diagnosis, Node and Python debugging, repository-specific proof). Some need companion skills selected in the same install; the pack README lists them.

### HyperFrames router only

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --skill hyperframes
```
