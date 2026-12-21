# model-capability-router

![model-capability-router](assets/readme-banner-unnumbered.jpg)

Pick an available model and thinking level.

## Install

Install [model-capability-router from ClawHub](https://clawhub.ai/theangrypit/model-capability-router).

## Quick start

Describe a task and ask which configured model and thinking level fit. Review the recommendation before changing any default.

See [SKILL.md](SKILL.md) for the full agent workflow.

## Build the OpenClaw edition

From the repository root, run `python3 scripts/build-openclaw-router.py NEW_DIRECTORY`. The builder verifies the canonical policy, emits only the OpenClaw contract and retains the generated task table for the preset builder. Rebuild after a policy change. A release must match the fresh export. The build never writes to the installed skill.
