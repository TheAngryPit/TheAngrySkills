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
policy, install the preset builder too and invoke it explicitly. The three
Aegis skills also require an explicit command.

| Skill | Version | When to use it |
| --- | --- | --- |
| [Model Capability Router](skills/model-capability-router/SKILL.md) | 1.3.0 | Use Astra 6.3 medium for daily work, high for coordination and Sol 6.2 medium for supervised implementation. Check the actual OpenClaw route before recommending a switch. |
| [Model Routing Preset Builder](skills/model-routing-preset-builder/SKILL.md) | 1.1.0 | Make policy drafting an explicit OpenClaw command. Read task choices from the router, preserve existing settings and separate Codex role presets. |
| [Docs Skill Builder](skills/docs-skill-builder/SKILL.md) | 1.0.8 | Generate portable OpenClaw references with a source index and verified paths. Keep refresh commands in the source bundle and request Markdown for Microsoft Learn pages. |
| [Continuity Handoff](skills/continuity-handoff/SKILL.md) | 1.0.4 | Resolve the bundled packet writer in the active workspace and verify the receiving session. Explain the Control UI main-session reset exception. |
| [OpenClaw Custom Build Validation](skills/custom-build-validation/SKILL.md) | 1.0.4 | Check installed OpenClaw skills against ClawHub release evidence. Reserve Git comparisons for source checkouts and clarify local and remote requirements. |
| [Aegis Communication Discipline](skills/aegis-communication-discipline/SKILL.md) | 1.0.2 | Use the explicit chat command for concise updates. Distinguish shared-channel delivery, checkpoints and handoff acceptance. |
| [Aegis HTML Ledger](skills/aegis-html-ledger/SKILL.md) | 1.0.3 | Resolve the active workspace before saving a local checkpoint. Check what another OpenClaw session can actually read and keep cloud copies optional. |
| [Aegis Structured Execution](skills/aegis-structured-execution/SKILL.md) | 1.0.3 | Track ownership, proof and recovery across OpenClaw sessions and hosts. Preserve the checkpoint when a companion skill or file writer is unavailable. |
| [Writing for Astra](skills/writing-for-astra/SKILL.md) | 1.0.4 | Check a prompt against the same tasks before and after each cut. |
| [Zoom Out](skills/zoom-out/SKILL.md) | 1.0.0 | Reconsider a project and prove what can go. Invoke manually with `/skill zoom-out`. |
| [Video Frame Review](skills/video-frame-review/SKILL.md) | 1.0.4 | Declare the three required binaries in OpenClaw. Resolve the bundled CLI and sampling test from the installed skill and check Pillow in the active runtime. |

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
