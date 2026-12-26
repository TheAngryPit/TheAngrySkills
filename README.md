# TheAngrySkills

[![Skill stack CI](https://github.com/TheAngryPit/TheAngrySkills/actions/workflows/skill-stack-ci.yml/badge.svg)](https://github.com/TheAngryPit/TheAngrySkills/actions/workflows/skill-stack-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![npx skills](https://img.shields.io/badge/npx%20skills-TheAngrySkills-111111)](https://www.skills.sh/theangrypit/theangryskills)

A curated skill layer for agent fleets: owned workflows, adaptations, preserved skills, and mirrors, installed by name with `npx skills`.

[Pstack for Codex](PSTACK.md) bundles Lauren Tan’s workflows and their dependencies. Install the base before adding Extras.

| | |
| --- | --- |
| What it is | Agent skills (`SKILL.md` folders) for execution discipline, proof, model routing, skill hygiene, engineering and design work |
| Size | 197 individual skills, including 144 mirrors in 7 families. The Codex marketplace separately offers 63 Pstack skills and 37 Extras. |
| Installs with | The Skills CLI (`npx skills add`); the examples target Codex with `-a codex` |
| Mirrors | Kept under `skills/mirrors-*`, with upstream provenance |
| Checks | `Skill stack CI` runs the tests, a catalog check and a security gate |
| License | MIT for owned content; upstream material is not relicensed here |

## Install

List what is available:

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --list
```

Install one skill into the current project, or globally for Codex:

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --skill skill-catalog-curator
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --skill skill-catalog-curator -g -a codex
```

`--list` shows the individual catalog. Use the Codex marketplace for Pstack. Install by name, and read a skill's `SKILL.md` and scripts before you install it. Skip `--full-depth`: it also finds six held Cursor adaptations under `sources/` that are not meant for install.

Install discipline, per-skill notes and companion skills: [docs/install.md](docs/install.md).

## Zoom Out. Aim Higher. Start From Now.

| Ask | Use |
| --- | --- |
| What are we really trying to deliver? | [Zoom Out](skills/engineering/zoom-out/SKILL.md) challenges the current approach. |
| What would make the result dramatically better? | [Aim Higher](skills/engineering/aim-higher/SKILL.md) tests a more ambitious target. |
| Where does proven capability stop reaching customers? | [Start From Now](skills/engineering/start-from-now/SKILL.md) connects product choices, project funding and team responsibilities. |

[Angry Mode](skills/engineering/angry-mode/SKILL.md) picks a workflow from the current task and works without a private stack. [Aim Higher Evil](skills/engineering/aim-higher-evil/SKILL.md) coordinates a search across authorized sessions and tests the strongest claim independently. For a single owner, use Aim Higher.

Each of the three methods works alone. [Hiveway](skills/engineering/hiveway/SKILL.md) carries one case through all three. When an old limit rules out a better approach, **Check Again**. Test whether that limit still holds under the same conditions.

```bash
npx skills add https://github.com/TheAngryPit/TheAngrySkills.git --skill hiveway zoom-out aim-higher start-from-now -g -a codex
```

## What is inside

| Path | Skills | For |
| --- | --- | --- |
| [`skills/core/`](skills/core/) | 12 | Execution discipline, proof, model routing, skill hygiene |
| [`skills/engineering/`](skills/engineering/) | 17 | Contribution and maintainer guides, goal and skill authoring, workspace reuse, release checks, continuity and engineering tools |
| [`skills/engineering/openclaw-core/`](skills/engineering/openclaw-core/README.md) | 12 | Adapted OpenClaw core workflows, with upstream provenance |
| [`skills/design/`](skills/design/) | 3 | Illustrator, Penpot and shadcn Typeset |
| [`skills/founder-gtm/`](skills/founder-gtm/) | 9 | Preserved founder sales and outreach workflows; every outbound action needs human approval |
| `skills/mirrors-*/` | 144 | Outside skill packs, one folder per source ([docs/mirrors.md](docs/mirrors.md)) |

Category rules: [docs/skill-categories.md](docs/skill-categories.md).

## Mirrors

A mirror is a copy of an outside skill pack, kept so it can sit next to the owned skills without name collisions. Most families add a source prefix (`openclaw-`, `marketing-` and others); one family keeps its upstream names. Mirrors keep the upstream README, license and notices where the source ships them.

Mirror updates arrive as PRs. A daily sync refreshes eight families and turns on auto-merge, so its PR merges once the required `Codex review gate` check passes ([RULES.md](RULES.md), R4). A second daily workflow checks the other two families and only opens review PRs.

Every family is listed in the install catalog ([`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)), so `--list` shows all 144 mirrored skills. Nothing is installed until you pick it. Families, prefixes and the refresh process: [docs/mirrors.md](docs/mirrors.md).

## Security

Skills are executable instructions for agents, so treat every script, install command and mirror as a supply-chain surface. Before trusting a skill, check what it reads or writes, whether it runs commands, changes global state, or touches secrets, hooks, MCP servers or CI, and whether its source and license are clear.

Scan a skill locally with `scripts/theangry-skills.mjs security scan <skill-path> --json`. Report concerns as described in [SECURITY.md](SECURITY.md).

## Contributing

The repo is open source and curated. `main` is protected, a community PR is a proposal, and passing CI alone does not get a new skill or mirror merged. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [PR safety minimums](docs/pr-safety-minimums.md) first. Use [Discussions](https://github.com/TheAngryPit/TheAngrySkills/discussions) for questions and ideas.

## Development

Needs Python with `pytest` and Node.js. The same checks run in CI ([`skill-stack-ci.yml`](.github/workflows/skill-stack-ci.yml)):

```bash
python -m pytest -q tests skills/engineering/video-frame-review/tests/test_sampling.py
scripts/theangry-skills.mjs check --root skills --profile shared
python scripts/security-gate.py skills
```

[RULES.md](RULES.md) maps each repo rule to what enforces it.

## License

Owned content is released under the [MIT License](LICENSE). Adapted, mirrored, preserved, and generated third-party material is not relicensed here. The preserved founder GTM pack does not include an upstream license.
