---
name: pstack-make-bot-ui
description: Build a web interface for an agent action on any backend.
---

Identify the supported trigger and its input schema. Start with one action and a local mock. Bind the server to loopback. Keep the webhook address and credentials server-side. Accept only named actions with validated inputs, authenticated callers and checked origins. Never forward arbitrary commands.
Show the proposed effect and ask before consequential actions. Disable duplicate submissions and use a request ID for retries. Show receipt and completion separately. Test unauthorized callers, invalid data, replay, timeout and success. Inspect browser traffic for leaked secrets. Get approval before enabling remote access or sending a real event.
