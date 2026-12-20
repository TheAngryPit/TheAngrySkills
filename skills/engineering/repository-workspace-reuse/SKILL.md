---
name: repository-workspace-reuse
description: Reuse one base Git clone per repository and environment. Use when creating a checkout, starting parallel work, validating a PR, or preparing a build workspace.
---

# Repository Workspace Reuse

Match the remote, branch and actual working directory before reusing a checkout. A clean branch in a second clone may lack the user’s uncommitted changes.

1. Identify the canonical repository and the current environment. Locate its existing base clone through the workspace registry, known paths, or the installed Git tools. Verify the remote identity, required revision, and relevant worktrees with Git. Fetch missing refs into the base when appropriate.
2. For read-only inspection, use Git against the existing clone or reuse the checkout already at the required revision. For changes, reuse the worktree owned by this task when suitable. When concurrent work or a different revision needs isolation, create a linked worktree from the verified base at the intended ref. Keep base and unrelated working trees out of task mutations.
3. Share compatible package stores, toolchains and build caches through the native tooling. Materialize dependencies and build output only where the task needs them. Keep credentials, runtime state, permissions and incompatible dependencies isolated.
4. Use a separate clone only when the base or its common Git directory is unavailable in the target environment, or when an access boundary, incompatible repository configuration, or a required test depends on isolation. Record the concrete reason and owner with the task. Multiple branches, PRs and agents can normally use worktrees from the same base.

When handing off or completing work that generated storage, use `task-storage-closeout`.
