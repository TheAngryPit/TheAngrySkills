---
name: managing-shadcn-typesets
description: Use when a project renders Markdown or semantic HTML in docs, articles, changelogs, notes, or streaming chat and needs shadcn/typeset adoption, an approved typography preset, a new preset, or a controlled upstream refresh.
---

# Managing shadcn Typesets

Compare the same real paragraph, long heading and code sample at the narrowest and widest target widths. Verify the rendered font and line breaks before approving a preset.

Use the operator's approved `shadcn/typeset` snapshot and preset catalog. Preserve
the upstream implementation; vary typography through preset classes.

## Route

| Request | Action |
|---|---|
| Style rendered Markdown | Select and preview an approved preset. |
| Add Typeset to a project | Produce an install plan, then apply after approval. |
| Existing presets do not fit | Propose one new preset in the source repository. |
| Update Typeset or presets everywhere | Check upstream and prepare a reviewed source update; do not overwrite projects. |

The canonical registry is `assets/presets.json`; preset CSS is
`assets/typeset-presets.css`. Run `python3 scripts/typeset_system.py --help`
from this skill directory before composing a command. Use only listed flags.

## Adopt In A Project

1. Inspect the project framework, package manager, `components.json`, global CSS,
   Markdown renderer, theme tokens, fonts, and existing prose styles.
2. Run `list-presets`; choose the narrowest approved preset matching the surface.
3. Run `plan-install --project <path> --preset <name>`. Review every destination
   and collision. Existing project files are never silently overwritten.
4. Apply only after operator approval with the exact plan and `--apply`.
5. Import the generated `typeset.css` after Tailwind, then `typeset-presets.css`.
   Wrap content with `className="typeset typeset-<preset>"`.
6. Verify representative headings, lists, links, code, tables, media, light/dark,
   narrow/wide layout, and streaming append behavior where relevant.

Shadcn components (anything with `data-slot`) inside `.typeset` keep their own
styles. A nested `.typeset` wrapper explicitly enables prose styles inside a
component without styling its slots. That re-entry requires browser support for
CSS `@scope`; otherwise the upstream slot exclusion still applies.

The project owns the copied CSS. Record the registry version and upstream commit
in the generated provenance file. Project-local edits remain local until the
operator chooses to promote them.

## Create A Preset

Create a shared preset only when the catalog cannot express a recurring surface.
Project-specific brand typography stays project-local.

1. Compare every approved preset and state the unmet requirement.
2. In the source repository, preview the exact command and review its CSS and
   catalog entry:

```bash
python3 scripts/typeset_system.py create-preset \
  --name release-notes \
  --surface "release notes" \
  --size 14px \
  --leading 1.6 \
  --flow 1em
```
3. Use only the Typeset controls needed by the requirement. Prefer `size`,
   `leading`, and `flow`; add font variables only when the preset owns fonts.
4. Repeat that exact command with `--apply`, then run `validate`.
5. Test the preset against docs, article, chat, element, dark, and narrow fixtures.
6. Keep status `candidate` until human visual approval changes it to `approved`.

Do not invent a renderer, token schema, package, or automatic version resolver in
place of `shadcn/typeset`.

## Refresh Upstream

Read [the upstream contract](references/upstream.md) before refreshing. Only `check-upstream` contacts the GitHub API. It uses GITHUB_TOKEN or GH_TOKEN if present. Run it without those variables for anonymous access. The pinned CSS includes the [shadcn MIT license](assets/LICENSE-shadcn.md).

1. Run `check-upstream`; it reports the pinned and current upstream commits. CI
   uses `--fail-on-update` to request review when they differ.
2. If they differ, inspect the upstream CSS and documentation diff in a sandbox.
3. Update the pinned asset and provenance only through a reviewed source change.
4. Run validation, security review, fixture rendering, and visual comparison.
5. Promote and install the accepted skill version from its source-controlled repo.

An upstream release, green CI, or successful sandbox render does not authorize
project updates. Agents consume the newest **approved registry version** available
in their installed skill; projects update through explicit diffs.

## Completion Contract

Report:

- upstream commit and registry version used;
- selected or created preset and status;
- exact project files added or changed;
- visual/automated proof run;
- local overrides and unresolved collisions;
- whether work is source-authored, installed, or project-adopted.
