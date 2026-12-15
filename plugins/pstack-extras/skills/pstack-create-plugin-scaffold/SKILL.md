---
name: pstack-create-plugin-scaffold
description: Complete a Codex plugin scaffold with a working first task.
---

Use the native create-plugin skill when available. Otherwise follow the current Codex plugin specification. Start with one realistic request and define what should stay outside the plugin. Reuse an existing integration when it already owns the capability.
Inspect the generated manifest and package contents. Add only missing task instructions, fixtures and a minimal user example. Install in a disposable Codex home. Verify discovery, run the example and check an adjacent request does not trigger it. Report missing prerequisites. Leave publication to the owner.
