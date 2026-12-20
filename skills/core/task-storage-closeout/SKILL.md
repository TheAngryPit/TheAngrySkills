---
name: task-storage-closeout
description: Review generated storage at task closeout. Use when completing or handing off work that leaves temporary worktrees, builds, caches, or proof artifacts.
---

# Task Storage Closeout

Count recoverable space once. Hard links, shared objects and multiple paths to the same checkout can make several large entries describe the same bytes.

1. Identify the task's worktrees, dependency trees, build output, archives and proof environments. Check running consumers, service and CLI entry points, ongoing work and rollback dependencies. A build directory used by an installed service is live.
2. Keep the exact revision and rebuild inputs, the final evidence, and unique work. Before retiring a checkout, check tracked and untracked changes, ignored paths that might contain unique data, stashes, worktree locks and unpublished commits. Verify the selected durable home or remote before relying on it. A matching commit does not account for local files.
3. Once delivery has been verified, retire task-owned, reproducible intermediates within the existing authorization. Follow the applicable Trash and explicit permanent-removal rules. Check exact resolved paths and use the native worktree lifecycle for registered worktrees. Record specific retained dependencies or blocked cleanup with the task owner and a resumption condition.
4. Verify the targets after cleanup. For disk-space work, measure actual free space on the affected volume. Report files in Trash, shared links and virtual-disk usage separately from reclaimed host bytes.

Use `repository-workspace-reuse` before the next checkout.
