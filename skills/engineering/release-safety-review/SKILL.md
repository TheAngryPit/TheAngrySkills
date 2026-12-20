---
name: release-safety-review
description: "Check whether software is ready for public distribution. Use when preparing a release candidate, public beta, package, plugin, signed download or registry upload, or when commercial terms, distribution or data flows change. Skip local debugging, routine merges and release-note edits alone."
---

# Release safety review

Give a decision for each artifact and channel. State what is ready, what is blocked and the smallest check that would change the decision. Reuse evidence from the release owner for the exact revision and artifact. This review grants no authority to publish, switch accounts, upload files or change a registry.

## Before distribution

1. **Identify the release.** Record the responsible publisher, audience, jurisdictions, version, commit, channel and account. Check the actual license, commercial model, services and third parties receiving personal data, including inference providers. For a planning request, list missing facts without assuming approval.
2. **Check obligations.** Verify applicable dates, mandatory rights, licenses, privacy disclosures, retention and a private vulnerability reporting route against current primary sources. Include transitive dependencies and bundled assets. A free beta or MIT label alone settles none of these questions. Flag unresolved legal applicability for qualified review. Reassess after changes to monetization, markets, hosting or data flows.
3. **Inspect what ships.** Tie the final archive to the reviewed revision, builder and dependency tree. Inspect its actual contents, links and notices. Check for credentials, personal metadata, absolute build paths (including embedded Rust paths), unintended files and unsafe extraction paths. Report sensitive findings by location only. Compute and record the whole artifact’s SHA-256 after packaging. Compare it with the expected digest and provenance. A matching hash alone does not establish a trusted origin.
4. **Test the delivery path.** Use a clean, authorized environment and the intended installation method. Verify initial execution, upgrade and rollback where applicable. On macOS check the signer, timestamp, signature scope, notarization result, ticket and Gatekeeper assessment on the appropriate deliverables. A signed native hook does not cover adjacent JavaScript or the enclosing tarball. Record unsupported checks separately from failures.
5. **Check release notes when included.** Use the release owner’s range. If installed, consult the release credits section of `theangry-maintainer`. Otherwise compare the landed commits, linked reports and retained contributions to the credits. Check for omitted changes, reverted claims and missing thanks against the actual artifact. If that guide is unavailable use the repository’s release manifest and flag gaps. Keep notes-only corrections separate from binary verification.
6. **Decide.** Bind the result to the version, digest and channel. Stop the affected distribution on a mismatch, disclosure risk or missing required proof. Keep independent work moving. Before any authorized publication, recheck the account, public contents and exact scope of consent. If the binary or packaged artifact changes, invalidate artifact-specific inspection, signature and delivery proof; identify and rerun affected checks against the new digest even when version and commit are unchanged. Publication remains a separate authorized action. A dry run ends here.

## After a separately authorized publication

Download the public artifact as a user would. Compare its digest to the reviewed archive and verify a clean install before updating a Homebrew tap or pointing another channel at it. If that check fails, hold dependent channels, preserve redacted evidence and identify the rollback or incident owner. Record the version, digest, verified download, unresolved risks and recovery path. Never claim a public download was tested from local evidence.

## Primary sources

Use the current rules for the destination. For EU and Portuguese distribution start with the [Cyber Resilience Act](https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng), [product liability directive](https://eur-lex.europa.eu/eli/dir/2024/2853/oj/eng), [Portuguese consumer law](https://diariodarepublica.pt/dr/detalhe/decreto-lei/84-2021-172938301) and [EDPB guidance](https://www.edpb.europa.eu/sme/learn-the-basics/data-controller-or-data-processor_en). Check the license shipped with the artifact against its [MIT text](https://opensource.org/license/mit) when applicable. For macOS see [Apple notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution).
