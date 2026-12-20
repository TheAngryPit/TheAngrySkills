# Upstream Contract

Source: `shadcn-ui/ui`

- Documentation: `apps/v4/content/docs/(root)/typeset.mdx`
- CSS: `apps/v4/app/(app)/(typeset)/typeset.css`
- Builder: `https://ui.shadcn.com/typeset`
- License: MIT

Typeset is one CSS file copied into and owned by the consuming project. The
`.typeset` class enables it. Preset classes adjust font variables and three rhythm
controls: `--typeset-size`, `--typeset-leading`, and `--typeset-flow`.

Preserve these upstream properties during refresh:

- project-owned CSS rather than a runtime dependency;
- `@layer components` and low-specificity `:where()` selectors;
- `not-typeset` and `data-not-typeset` opt-outs;
- one-direction block spacing for streaming stability;
- theme-token inheritance;
- real semantic tables and the optional `typeset-scroll` wrapper.

`assets/provenance.json` pins each upstream file to the last commit that touched
it: `css_commit` and `docs_commit`. The two commits differ whenever only one file
changed upstream, so `check-upstream` compares each path to its own pin. A
refresh re-pins only the files it reviewed, and updates `css_sha256` to match the
vendored `assets/typeset.css`.

Components carrying `data-slot` keep their own styles inside `.typeset`; a
`data-slot` element placed directly in the flow gets the standard space above
(upstream `4233ed1`). The installer appends a project-local `@scope` rule to the
project copy of `typeset.css`, reusing the pinned prose declarations only
inside explicit Typeset wrappers under a slot. The vendored source and its
pin stay byte-identical; `check-project` compares against the generated copy.

Never fetch `latest` directly into a project. Refresh the pinned snapshot by
exact commit, review the diff, then promote an approved registry version.
