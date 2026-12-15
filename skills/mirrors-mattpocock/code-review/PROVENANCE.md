# code-review: approved adaptation

Source: [Matt Pocock skills](https://github.com/mattpocock/skills).
Original integration source revision: 3cca18b368ae95cdbdebbff572ccafa662551015.
Operator approved batch 01 on 2026-09-12. MIT attribution is retained in LICENSE.

## What changed and why

Include requested staged, unstaged and untracked work in WIP reviews; shorten the selection description. Preserve the independent Standards and Spec reviewers and their reporting contract.

The exact approved difference is [ADAPTATIONS.patch](ADAPTATIONS.patch).
Basis: [OpenAI Astra guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
These changes preserve the selected workflow; no measured performance or allowance improvement is claimed.

Historical upstream review: `24fe0ef7737efae15c87225755e9f6f5965e4888` on 2026-10-05. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `4588b32ecab9ecc9fc8cc6b6c5e7d675b6004b0d` on 2026-10-06. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `49dd158d1076134a641b33efb035946536778336` on 2026-10-19. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `a496f5513d4a4cf889bc48e189e579f4b0bdf6aa` on 2026-10-31. Per-file source hashes are recorded in UPSTREAM.json.

Historical upstream review: `8497ce434abe59d36dc159ef47d46b4f84912c4f` on 2026-12-13. Per-file source hashes are recorded in UPSTREAM.json.

Current upstream review: `295a2de07ad67c3a37665d2784377a030dcffac4` on 2026-12-15. Per-file source hashes are recorded in UPSTREAM.json.

## Upstream review

The daily Review Matt and Cursor pstack upstreams workflow opens or updates a
draft review pull request with a detector report when source files, supporting
files or license change; the Manual fallback for adapted Matt upstreams workflow
raises the same alert as a GitHub issue on demand. Neither overwrites this skill
or accepts a new baseline. UPSTREAM.json records reviewed hashes and commit.
During an approved review, scripts/sync-matt-adaptations.py builds in a temporary
directory, reapplies this patch and validates it. A patch conflict preserves the
published version. Review every new upstream change before merging.
