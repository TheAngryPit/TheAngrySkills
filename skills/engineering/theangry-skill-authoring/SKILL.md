---
name: theangry-skill-authoring
description: "Use when asked to turn a recurring workflow into a portable agent skill, adapt an existing skill or review its discovery, permissions and packaging. Skip ordinary edits to content produced by a skill."
---

# Skill Authoring

Start with one real request and a similar request that belongs elsewhere. Identify the source repository and the copy the intended host actually loads. If a change to an existing skill solves both cases, use that owner.

## Author at the source

Edit the maintained source, leaving installed copies and caches alone. Identify whether the result is private, public, generated or adapted. For generated content fix the generator. For borrowed work record its origin, revision, license and modifications. Keep personal policy, local paths and credentials outside the public package.

Give the skill a unique name and a description that separates the two requests. Put the user outcome and shortest supported procedure first. Move exceptional cases to linked relative references. Use scripts for repeatable checks. Declare prerequisites, writes, network use and recovery. Preserve platform permissions. A skill cannot authorize an action.

## Verify the package

1. Run the repository’s validator and focused tests. Check frontmatter, duplicate names, links, missing assets and paths that escape the package.
2. Preview discovery with the intended client. For the skills CLI, use `npx skills add <source> --list`. Inspect the names before selecting explicit targets. Stop on broken links, unresolved collisions or repeated installer failures.
3. In an authorized test scope install only the candidate. Verify its resolved path, version and bundled files. In fresh contexts try the matching request and the near miss without naming the skill. Inspect the selected guide and actual outcome for each.
4. Report source, installed revision, checks and unverified behavior separately. If a host is unavailable, state which routing checks remain open.

Before public promotion inspect the exact distributed files, third-party notices and security findings. Resolve private references, unexpected executables and missing attribution. Keep publication and installation separate. After approval install from the accepted source and confirm that no old workspace copy shadows it.
