# The pstack guide

pstack works best when you stop micromanaging the agent. You describe what you want and how you'll know it's done. `$pstack-poteto-mode` picks the playbook, runs the other skills as the steps need them, and shows you the evidence. This guide teaches that habit with realistic prompts.

Here's what you'll learn:

1. [Set up pstack](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/01-setup.md). Install the plugin and pick your models.
2. [Route work through `$pstack-poteto-mode`](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/02-poteto-mode.md). Give it a goal and watch it pick a playbook.
3. [Understand the code](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/03-understand.md). A read-only investigation, then `$pstack-how`, `$pstack-why`, `$pstack-teach`, and `$pstack-recall` before you edit anything.
4. [Design the change](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/04-design.md). `$pstack-architect`, `$pstack-arena`, `$pstack-swarm`, `$pstack-interrogate`, prototypes, and plans before code locks in a shape.
5. [Build and clean the change](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/05-build-and-clean.md). The build playbooks, `$pstack-tdd`, `$pstack-unslop`, and `$pstack-no-comments`.
6. [Verify and ship](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/06-verify-and-ship.md). Prove behavior on the real app, formally verify what tests rarely reach, vet numbers with `$pstack-benchmark-checklist`, then open a focused PR and drive it to merged.
7. [Run work while you sleep](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/07-overnight.md). Trust before loops, an overnight contract, a decision log you can audit, and Projects and automations that scale past one agent.
8. [Steer with principle names](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/08-principles.md). The 24 names that redirect an agent mid-task.
9. [Make it yours](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/09-make-it-yours.md). Your own mode, `$pstack-correct` for repeated mistakes, and how to test a skill change.
10. [Recipes and pitfalls](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/10-recipes-and-pitfalls.md). Prompts to copy and mistakes to skip.

Read the pages in order the first time. After that, each page stands alone.

When you're stuck, or can't tell which skill fits, type [`$pstack-poteto-help`](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/skills/poteto-help/SKILL.md) with your question:

```text
$pstack-poteto-help which skill should i use to review this branch?
```

It answers, hands you a prompt to send, and links the skill or guide page the answer came from. It doesn't start the work, because a pstack run spends real tokens, so you send the prompt when you're ready. It runs only when you type it.

## If you only remember one thing

Give the agent a goal and a way to check it, in your own words:

```text
$pstack-poteto-mode the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
```

You don't need to name a playbook or list skills. "repro first" and a checkable outcome are all the routing signal `$pstack-poteto-mode` needs. It matches the Bug fix playbook, copies the steps into a todo list, and calls the right skills as each step fires.

Next: [Set up pstack](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/docs/guide/01-setup.md).
