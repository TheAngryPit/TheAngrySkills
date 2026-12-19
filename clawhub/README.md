# OpenClaw editions for ClawHub

These are the public source folders for the [@theangrypit skills on ClawHub](https://clawhub.ai/theangrypit)
updated together in this release. Each folder under [skills](skills) is an
independent package. This distribution branch keeps the OpenClaw editions
separate from the main skill installer.

## Try one skill

Use the intended OpenClaw agent ID in place of `main`.

```sh
openclaw skills install @theangrypit/model-capability-router --agent main
openclaw skills info model-capability-router --agent main --json
openclaw skills check --agent main --json
```

In a fresh session, try `/skill model-capability-router Which model would you use to review this PR?`
The recommendation leaves the active model unchanged. To draft a reusable
policy, install the preset builder too and invoke it explicitly. Aegis Structured Execution and
Communication Discipline require explicit commands. Aegis Ledger also supports
automatic selection and keeps the existing `aegis-html-ledger` install name.
Its local renderer requires Python 3.10+. To check the shared files before
packaging, run `python3 scripts/sync-isa-edition.py /path/to/authoring-checkout --check`.

| Skill | Version | When to use it |
| --- | --- | --- |
| [Model Capability Router](skills/model-capability-router/SKILL.md) | 1.3.1 | Verify capabilities on the active agent and channel before recommending a route. |
| [Model Routing Preset Builder](skills/model-routing-preset-builder/SKILL.md) | 1.1.1 | Check for redundant edits and preserve inherited settings during rollback. |
| [Docs Skill Builder](skills/docs-skill-builder/SKILL.md) | 1.0.9 | Check the source revision and distinguish missing coverage from missing features. |
| [Continuity Handoff](skills/continuity-handoff/SKILL.md) | 1.1.0 | Check the ISA digest on transfer and carry pending operations to the receiver. |
| [OpenClaw Custom Build Validation](skills/custom-build-validation/SKILL.md) | 1.0.5 | Verify which build served the test and distinguish review, validation and adoption. |
| [Aegis Communication Discipline](skills/aegis-communication-discipline/SKILL.md) | 1.0.3 | Report what changed since the last update and show how a blocker cleared. |
| [Aegis Ledger](skills/aegis-html-ledger/SKILL.md) | 1.1.0 | Generate the local view from ISA.md and check interrupted work before retrying. |
| [Aegis Structured Execution](skills/aegis-structured-execution/SKILL.md) | 1.0.4 | Keep failed checks visible across interruptions and verify uncertain outcomes before repeating work. |
| [Writing for Astra](skills/writing-for-astra/SKILL.md) | 1.0.6 | Compare unlabeled outputs and check which account performed each action. |
| [Zoom Out](skills/zoom-out/SKILL.md) | 1.0.1 | Stop exploring when options repeat the same trade-off. |
| [Video Frame Review](skills/video-frame-review/SKILL.md) | 1.1.1 | Review picture and sound together when available. Scan local exports for brief flashes and holds, then compare matching timelines and inspect the evidence. |

## Check a release

Use the package paths on this branch, the versions in [releases.json](releases.json)
and the publisher and categories in the [catalog](../config/clawhub-skills.json).
The ClawHub slug for custom builds is `custom-build-validation`. Its source
checkout has a different name. The catalog paths refer to the authoring tree.

```sh
python -m pytest -q tests/test_clawhub_openclaw.py
node scripts/theangry-skills.mjs check --root clawhub/skills --profile shared
python scripts/security-gate.py clawhub/skills
```

Review script changes against the previous release, then preview each package
with the ClawHub CLI. Publish from the reviewed commit with the exact source
path and commit SHA. Compare the registry archive with those Git bytes before
reporting a public release. A successful upload can still be awaiting review.
