# retro: approved adaptation

Source: [https://github.com/mattpocock/skills.git](https://github.com/mattpocock/skills.git).
Original integration source revision: 959a8e9f1edc3adbe2f7e3054bb6fbefa6696260.
Operator approved the final Matt Pocock integration on 2026-09-12. MIT attribution is retained in LICENSE.

## What changed and why

Use the Astra writing route, scope coding-standards and instruction review to the active harness, and describe implementation and review responsibilities from actual evidence. Port the upstream deterministic-check guidance: inspect the repository's own check path before proposing a guardrail, treat absent guardrails as a finding, and route mechanical coding-standard violations to deterministic checks while reserving judgement calls for prose guidance.

The exact approved difference is [ADAPTATIONS.patch](ADAPTATIONS.patch). The patch file contains only the approved overlay.
Basis: [OpenAI Astra guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
No additional behavior was invented during integration.

Historical upstream review: `24fe0ef7737efae15c87225755e9f6f5965e4888` on 2026-10-05. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `4588b32ecab9ecc9fc8cc6b6c5e7d675b6004b0d` on 2026-10-06. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `49dd158d1076134a641b33efb035946536778336` on 2026-10-19. Per-file source hashes are recorded in UPSTREAM.json.

Current upstream review: `dc4eb4d7e5e8c7a6720fb10d7823984ad11b49bf` on 2026-12-14. Per-file source hashes are recorded in UPSTREAM.json.

## Upstream review

The daily Review Matt and Cursor pstack upstreams workflow opens or updates a
draft review pull request with a detector report when source files, supporting
files or license change; the Manual fallback for adapted Matt upstreams workflow
raises the same alert as a GitHub issue on demand. Neither overwrites this skill
or accepts a new baseline. UPSTREAM.json records reviewed hashes and commit.
During an approved review, scripts/sync-matt-adaptations.py builds in a temporary
directory, reapplies this overlay and validates it. A patch conflict preserves the
published version. Review every new upstream change before merging.
