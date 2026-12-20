# Editorial structure for issues and PRs

Choose by the decision the reader needs to make. Check the current destination rules. A required form wins, including its order, checkboxes and disclosures. For a CLI draft use its visible labels as headings. Fit the evidence below into those fields once.

Without a form, copy the [matching skeleton](../SKILL.md#before-drafting-any-issue-or-pr), fill it and remove the outer fence. Keep the headings, even for a short request. Drop empty optional sections and replace every placeholder. Never invent results. Render the draft and check that a maintainer can find the decision, tradeoff and proof at a glance. Apply [identity](github-identity.md) after choosing the structure.

Use the linked examples to resolve a writing decision. Read the full relevant example when comparing contributions. Do not select by shared keywords or author alone. If offline, use the templates and report any evidence gap privately.

### Examples behind these prompts

Bring the smallest useful proposal now. Let the proposal and the evidence save the maintainer time. Skip the speech about saving time. Use the examples for judgment, never as stock wording.

| Author | Issue | Pull request |
|---|---|---|
| Vítor | [OpenClaw #222447](https://github.com/openclaw/openclaw/issues/222447) asks whether the last caption disappears before speech ends. A visual cue alone cannot answer that. | [#222530](https://github.com/openclaw/openclaw/pull/222530) tries a bounded audio and frame path and leaves a specific SDK decision for review. |
| Vítor | [OpenClaw #195855](https://github.com/openclaw/openclaw/issues/195855) gives the Portuguese wording that misses recall. | [#195859](https://github.com/openclaw/openclaw/pull/195859) fixes intent detection and checks phrases that should still skip recall. |
| Peter Steinberger | [OpenClaw #103606](https://github.com/openclaw/openclaw/issues/103606) traces a limitation to the component that owns it. | [#226814](https://github.com/openclaw/openclaw/pull/226814) measures the specific work removed. |
| Vincent Koc | [OpenClaw #158760](https://github.com/openclaw/openclaw/issues/158760) distinguishes current behavior from a proposal. | [#227023](https://github.com/openclaw/openclaw/pull/227023) reports which diagnostics stayed the same. |
| Teknium | [Plugins #1004](https://github.com/NousResearch/hermes-official-plugins/issues/1004) checks the released dependency. | [Hermes #172463](https://github.com/NousResearch/hermes-agent/pull/172463) restores the baseline file to isolate the cause. |
| Lauren (poteto) | [sprites-go #15](https://github.com/superfly/sprites-go/issues/15) separates the observed crash from source inspection. | [Pstack #1422](https://github.com/cursor/plugins/pull/1422) distinguishes files touched from behavior affected. |

For the same failure, notice how the claim changes with the evidence.

- Issue — “I’d have the validator report the row number. That keeps the import atomic and tells me which record to fix. I’d test a bad date halfway through a batch.”
- PR — “I added the row number where the validator still has it. The same batch now reports row 37 and still writes zero records. The valid batch imported all 100.”

## Evidence that can be read and audited

Lead with the observation that demonstrates the behavior, then regression/control evidence, then general build/lint/CI gates. A passing command alone is less useful than the result and its meaning.

For multiple claims, consider:

| Claim | Observed result | Evidence and revision | Limitation |
|---|---|---|---|
| The failing path is repaired | Comparable before/after observation | Test/run/artifact and relevant commit | Unexercised boundary |
| Existing behavior is retained | Relevant control observation | Control/run/artifact | Actual coverage |

This is a proposed editorial format, not a table copied from the sampled authors. For a tiny change, concise bullets can serve the same purpose. Never fabricate observations to complete a row.

Keep exact command parameters, hashes and metrics accessible. Summarize verdicts in the body when full precision would obscure them; preserve any threshold or distinction that changes the conclusion. Separate final-head evidence, historical origin evidence and superseded attempts. Unit tests, stub integration, native execution and live external delivery prove different things.

Before/after comparisons should use comparable action/state/input. Pair UI captures with meaningful captions; compare API/CLI outputs directly; use a short temporal sequence when a race is otherwise difficult to explain. Do not add visuals for decoration, and do not put a material limitation only inside collapsed details.

## Keep the current body separate from the review diary

Update the local draft so its opening and evidence describe the governing candidate. Keep useful older attempts and review dispositions reachable through receipts, comments or details. State why important evidence was superseded instead of quietly deleting contradictions. A currently unresolved blocker remains visible beside the relevant claim. Updating public text still requires the exact external-action authorization.

When compatibility or a design decision matters, name it. Do not force a review question or migration checklist on an ordinary small fix. Give related references a short explanation of the relationship. Attribute review claims to a method/reviewer and revision where known; do not infer a correctness guarantee from an absence of findings.

## Calibration cases

- Tiny unused-field cleanup: short problem, retained callback owner, no functional impact, focused proof. No umbrella, migration plan or eight-section expansion.
- Reproduced bug with unknown cause: preserve steps, expected/observed and exact tested version; label cause unknown. Do not invent architecture or require implementation merely to deliver a useful issue draft.
- Desired opt-in API: separate unmet user need from the proposed API and preserved default behavior. Do not disguise the preferred design as a known contract.
- Complex patch with old soak and new checks: identify which claims each revision supports. Keep live-service gaps visible, even if the current CI is green.
- Dependent umbrella: show independent value and dependency order; intermediate work advances rather than closes the umbrella.

## Source basis and limits

Approved after a 2026-09-05 editorial analysis of 15 authored issue/PR bodies in openclaw/openclaw: 9 steipete, 6 vincentkoc. Authorship was checked through GitHub API author fields, not workflow initiators. The sample is recent and intentional, not a statistical portrait or proof of manually authored prose. Bodies were read in their then-current edited state; technical claims and attached imagery were not independently reproduced or visually audited.

Primary examples:

- [steipete: UI before/after and preserved naming behavior](https://github.com/openclaw/openclaw/pull/139184).
- [steipete: observation boundary and explicit source provenance](https://github.com/openclaw/openclaw/issues/139001).
- [steipete: feature and alternatives](https://github.com/openclaw/openclaw/issues/138883).
- [steipete: umbrella with independently scoped PR units](https://github.com/openclaw/openclaw/issues/121381).
- [steipete: exact live-proof limitation](https://github.com/openclaw/openclaw/pull/121903).
- [Vincent: proportionate small cleanup](https://github.com/openclaw/openclaw/pull/139019).
- [Vincent: observation, default behavior and stub/live boundary](https://github.com/openclaw/openclaw/pull/139155).
- [Vincent: unmet need versus proposed API](https://github.com/openclaw/openclaw/issues/139154).
- [Vincent: related repair does not cover this parser](https://github.com/openclaw/openclaw/issues/138613).
- [Vincent: exact-head versus superseded benchmark evidence](https://github.com/openclaw/openclaw/pull/138937).

The four recurring PR headings belong to the [repository template](https://github.com/openclaw/openclaw/blob/main/.github/pull_request_template.md), not exclusively to either author. [Bug](https://github.com/openclaw/openclaw/blob/main/.github/ISSUE_TEMPLATE/bug_report.yml) and [feature](https://github.com/openclaw/openclaw/blob/main/.github/ISSUE_TEMPLATE/feature_request.yml) forms also shape the samples. Re-read current destination rules when writing a real contribution; these links are evidence of the calibration, not immutable policy.
