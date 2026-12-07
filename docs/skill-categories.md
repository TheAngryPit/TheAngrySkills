# Skill categories

This repo uses categories so the install surface stays navigable as the stack
grows. Categories describe how a skill behaves in real work, not only who wrote
the original idea.

The category system exists for five practical reasons:

- install ergonomics: install the narrowest useful set instead of everything
- collision control: avoid ambiguous names like `handoff`, `review`, or `browser`
- provenance: keep owned, mirrored, generated, and external material distinct
- safety review: active scripts, plugins, MCP, hooks, and install paths need a
  different gate than docs-only skills
- public sharing: make the repo understandable without requiring private local
  context

Behind that sits the reason the stack exists at all. Agents get better when
useful workflow knowledge becomes durable:

- repeated failures become rules, scripts, or skills
- repeated checks become deterministic tools
- long work gets checkpoints instead of noisy chat
- skill catalogs stay reviewable instead of becoming a junk drawer
- public installs stay narrow, attributed, and security-reviewed

## Core

`skills/core/` contains the public-safe TheAngryPit workflow layer. These skills structure long execution, manage proof, keep communication disciplined, preserve install hygiene, and route models or capabilities through explicit presets.

`model-capability-router` has two selectable editions in one canonical skill:
GPT-only and OpenClaw subscriptions. Both preserve explicit model choices without
a mandatory resolver or topology wrapper. `model-routing-preset-builder`
customises that single policy. Both use the normal repository as their sole
install source; Workbench must not publish duplicate routing skills.

Use this category when setting up a normal Codex machine or project workflow.

## Engineering

`skills/engineering/` contains development workflow skills that help create
docs, goals, implementation plans, durable cross-profile continuity packets, or
skill improvements. `continuity-handoff` keeps packet identity portable while
recording device-local recall paths as non-canonical observations.

`openclaw-custom-build-validation` validates PR heads, patch stacks, and custom
OpenClaw builds using OCM-managed local environments and conditional Crabbox
proof. It is owned workflow guidance, not an upstream mirror, despite sharing
the OpenClaw namespace. Official release campaigns remain separate.

`openclaw-core/` contains twelve selected Codex adaptations of OpenClaw core workflows. It is separate from the shared prefix-only mirrors, preserves upstream provenance/resources, and makes update/connection workflows explicit-only. See [the pack manifest](../skills/engineering/openclaw-core/manifest.json) and [install guidance](../skills/engineering/openclaw-core/README.md).

Use this category when the work is about shaping or executing code-facing workflow, not when you only need reference docs.

## Design

`skills/design/` contains visual and creative-tool operator skills.

Use this category when the work touches frontend taste, design tools, or visual execution.

## Knowledge

`skills/knowledge/` is reserved for knowledge workflow packs that are explicitly public-safe.

Private source-ingest, vault, editorial, personal voice, company strategy, and publication machinery stays out of this public repo unless a sanitized public rewrite is reviewed and promoted. Some future public knowledge entries may be nested packs. The pack folder is an organization boundary; the nested skill frontmatter remains the install and routing name.

## Founder GTM

`skills/founder-gtm/` contains preserved founder-led outreach and sales workflow
skills. These are curated local preservation skills, not a blind external mirror.

Use this category when the work is GTM, sales copy, warm intros, LinkedIn/X
outreach, or founder sales system design. Any outbound, email, social, CRM,
credential, or automation action still requires explicit human approval before
use.

## Documentation skills

Documentation skills are generated reference packs for projects, tools,
frameworks, and docs the operator wants available to agents.

They are not published in this public install surface by default. They can
contain upstream commands, privileged examples, or unsafe text as quoted
documentation. Do not treat them as active workflow defaults.

Documentation skills are not endorsement of every upstream command they contain.
They are a searchable reference layer for operator use and agent routing. Keep
their provenance visible and avoid rewriting upstream examples into owned
workflow rules unless a separate promotion decision accepts that logic.

## Mirrors

Mirrors are curated external skills, not generated docs and not owned workflow
logic. Public mirror promotion is selective: only accepted mirror families and
selected skills become installable here.

Prefixes are collision control. They keep a mirrored skill installable through
this repo without pretending it is TheAngryPit-owned or hiding which upstream it
came from.

Mirrors are curated copies for install hygiene. The upstream source remains the
origin of the content, license, README, and authorship. TheAngrySkills may adapt
names, folder placement, and catalog metadata so multiple skill packs can
coexist safely on one machine.

Approved mirror prefixes include:

- `openclaw-`
- `taste-`
- `vercel-agent-`
- `marketing-`
- `looper-`
- `effective-`
- `hyperframes-`
- `emil-`
- `cursor-`

An upstream name that is already product-namespaced may remain unchanged. The
HyperFrames mirror preserves `hyperframes`, existing `hyperframes-*` names, and
`remotion-to-hyperframes`; generic siblings receive the `hyperframes-` namespace.
The Emil mirror preserves existing `emil-*` names such as `emil-design-eng`;
generic siblings receive the `emil-` namespace. The family remains a separate,
explicit project-selection mirror and is not part of the owned default install
sets.

Mirror folders are created only when that source is intentionally mirrored.
The Cursor mirror is path-keyed: the `cursor-` prefix avoids collisions, and
duplicate upstream names receive their physical family name as an additional
qualifier. The source manifest records declared, dormant, indexed, and held
skills separately; a pinned source skill is not automatically an installable
Codex workflow.
