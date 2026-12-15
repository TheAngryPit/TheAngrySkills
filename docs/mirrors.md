# Mirror families

A mirror is a curated copy of skills from an outside source. It is kept so the skills can be installed next to this repo's own skills without name collisions, with upstream provenance kept intact. Mirrors are not owned TheAngrySkills work.

## Families

| Family | Skills | Source | Naming | Upstream check |
|---|---|---|---|---|
| [`mirrors-openclaw`](../skills/mirrors-openclaw/) | 9 | OpenClaw | `openclaw-` prefix | `Sync Curated Mirrors` |
| [`mirrors-taste`](../skills/mirrors-taste/) | 1 | Taste skills | `taste-` prefix | `Sync Curated Mirrors` |
| [`mirrors-vercel-agent-skills`](../skills/mirrors-vercel-agent-skills/) | 9 | Vercel Agent Skills | `vercel-agent-` prefix | `Sync Curated Mirrors` |
| [`mirrors-marketing`](../skills/mirrors-marketing/) | 53 | Marketing skills | `marketing-` prefix | `Sync Curated Mirrors` |
| [`mirrors-looper`](../skills/mirrors-looper/) | 3 | Looper | `looper-` prefix | `Sync Curated Mirrors` |
| [`mirrors-effective-html`](../skills/mirrors-effective-html/) | 8 | Effective HTML | `effective-` prefix | `Sync Curated Mirrors` |
| [`mirrors-emilkowalski`](../skills/mirrors-emilkowalski/) | 21 | Emil Kowalski | keeps existing `emil-` names, adds `emil-` to generic ones | `Sync Curated Mirrors` |
| [`mirrors-hyperframes`](../skills/mirrors-hyperframes/) | 9 | HyperFrames by HeyGen | keeps `hyperframes`, `hyperframes-*` and `remotion-to-hyperframes`, adds `hyperframes-` to generic ones | `Sync Curated Mirrors` |
| [`mirrors-mattpocock`](../skills/mirrors-mattpocock/) | 32 | Matt Pocock | keeps upstream names (no prefix), with approved overlays | `Review Matt and Cursor pstack upstreams` |
| [`mirrors-cursor`](../skills/mirrors-cursor/) | 108 | Cursor plugins | `cursor-` prefix; duplicate upstream names also get their family name | pinned snapshot; `cursor / pstack` is checked by `Review Matt and Cursor pstack upstreams` |

Total: 253 skills in 10 families. Counted with `find skills/mirrors-* -name SKILL.md | wc -l`.

Every family is listed in [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) as its own plugin group, so `npx skills add ... --list` shows all of them. Nothing is installed until you select it.

Family detail: [`mirrors-emilkowalski.md`](mirrors-emilkowalski.md), [`matt-adaptations.md`](matt-adaptations.md), [`sources/cursor-plugins/README.md`](../sources/cursor-plugins/README.md).

## Rules for a mirror

- Keep the source-specific prefix, or stay under an explicit source mirror family.
- Preserve the upstream README, license, copyright, and notices.
- Do not mix owned TheAngrySkills workflow logic into upstream material.
- Stay clearly marked as a curated mirror, not original work.

Known gap: the nine Vercel mirror skills carry no LICENSE file ([`RULES.md`](../RULES.md), "Seen once").

## How mirrors are refreshed

`Sync Curated Mirrors` ([`.github/workflows/sync-curated-mirrors.yml`](../.github/workflows/sync-curated-mirrors.yml)) runs daily for the families in [`config/mirror-sources.json`](../config/mirror-sources.json) and for the HyperFrames mirror. It discovers valid upstream skill directories, keeps each family's naming policy, rewrites only the frontmatter names and internal skill paths the prefix needs, validates the whole catalog, and opens or updates one PR (`automation/curated-mirrors`) when upstream changed. New or removed upstream skills and changed executable surfaces stay visible in that PR. The workflow dispatches `Skill stack CI` on the PR head and turns on auto-merge (`gh pr merge --auto --squash`), so the PR merges once the required checks on `main` pass, including the `Codex review gate` ([`RULES.md`](../RULES.md), R1 and R4).

`Review Matt and Cursor pstack upstreams` ([`.github/workflows/review-matt-cursor-upstreams.yml`](../.github/workflows/review-matt-cursor-upstreams.yml)) checks the Matt adaptations and the Cursor `pstack` plugin against their accepted revisions and opens review-only PRs. See [`upstream-review-automation.md`](upstream-review-automation.md).

The Cursor family uses a pinned snapshot and reviewed per-skill overlays. Its source, selected candidates, held skills, and manual update checks are in [`sources/cursor-plugins/README.md`](../sources/cursor-plugins/README.md).

## What is not published here

Generated documentation skills are not published here by default. When a tool or project matters, its docs can become a searchable, attributed reference pack, but a public docs pack is promoted deliberately, with provenance and safety review ([`skill-categories.md`](skill-categories.md#documentation-skills)).

Operator-specific packs, unpublished workflow experiments, private knowledge workflows, personal voice machinery, company or client strategy, and local maintenance helpers stay out of this repo unless a sanitized public rewrite is reviewed and promoted.
