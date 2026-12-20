# Credit people for the work they did

## Merge credit

Compare the issue, original PR, commits, reviews and final diff. Identify each person once by verified account. Keep links to the evidence. A login in pasted text is insufficient.

| Contribution | Where it belongs |
| --- | --- |
| Report, reproduction, trace, validation, translation feedback or review | Specific thanks in the thread and release notes where public and relevant |
| Authored code, docs, translation, tests or other material retained in the patch | Preserve the authored commit or attribute joint work in the resulting commit. Include release thanks |
| Superseded implementation with useful diagnosis | Link and thank the original contributor. Preserve Git attribution for any work actually carried over |
| Administrative merge or bot activity | Follow project policy. Never infer authorship from who clicked Merge |

Prefer a permitted merge that retains the original commits. Check the actual result even when GitHub prefilled a message.

- **Merge commit.** Confirm the original commits are reachable on the target. No need to list everyone again on the merge commit.
- **Rebase or cherry-pick.** Compare the rewritten commits to the source. Check authors and trailers on each retained patch. A new committer or SHA is expected.
- **Squash or rewritten joint patch.** Inspect the final author and editable commit message. Preserve the lead author and every other verified author of retained work exactly once. Reconcile prefilled trailers before adding any. Never repeat the primary author as a co-author. If a method cannot retain credit, choose another allowed method or pause the merge.

Before a squash, name the primary author, every co-author still owed credit and any missing address. If one person wrote the fix and another supplied the retained regression test, the test author needs Git credit too. Hold the squash until their chosen address is verified or use a permitted merge that preserves both commits. Keep this instruction out of the public issue reply.

Use each contributor's chosen GitHub-linked address, including their verified GitHub noreply address when appropriate. Never guess an ID or expose private email. Ask privately if necessary. Keep existing valid trailers. Use a blank line before the final trailer block and one line per person, with no gaps.

```text
Fix export when sync is disabled

Keep the local file available offline.

Co-authored-by: Contributor Name <verified-address>
```

Use the [GitHub co-author format](https://docs.github.com/en/pull-requests/committing-changes-to-your-project/creating-and-editing-commits/creating-a-commit-with-multiple-authors). A PR mention alone cannot supply commit attribution. Never manufacture a sign-off, approval or contribution. Before pushing, check each outgoing commit against the actual contributor list and any local attribution policy. If those rules conflict with actual authorship, preserve the original commits or escalate.

After landing, check the resulting commit on GitHub. For a squash, compare its **complete** set of expected author logins, with the primary author first. For a merge or rebase check the individual authored commits. Use this read-only helper from the skill folder on GitHub.com with an existing authenticated `gh` session.

```sh
python3 scripts/check_authors.py OWNER/REPO FULL_COMMIT_SHA primary-login coauthor-login
```

The check reports missing, unexpected, duplicate and unlinked accounts without printing emails. It checks the primary author and account list. It cannot establish intent or profile contribution counts. Without the helper use GitHub's commit view or the [Commit authors API](https://docs.github.com/en/graphql/reference/objects#commit). If credit is missing, report the discrepancy and propose a correction. Never rewrite shared history just to fix a credit.

## Release credits

Use the project’s existing changelog generator or release manifest first. This coverage check adapts [OpenClaw Changelog Update](https://github.com/openclaw/openclaw/tree/2e352f473ba70534f7d47d20d2bd14cec083fdf9/.agents/skills/openclaw-changelog-update).

1. Pin the repository, release line, previous published tag and target SHA. Verify ancestry. For a divergent series identify already shipped patches and backports before counting changes. For a first release inspect all included history. A stable release may include several betas. Compare against the previous stable release when describing what stable users gain.
2. Start with [GitHub's generated notes](https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes) when available. Preview without creating a release. For example, with verified shell variables and a previous tag, the [generate-notes endpoint](https://docs.github.com/en/rest/releases/releases#generate-release-notes-content-for-a-release) only returns proposed text.

```sh
gh api --method POST "repos/$repo/releases/generate-notes" \
  -f tag_name="$tag" -f previous_tag_name="$previous" -f target_commitish="$sha" --jq .body
```

3. Reconcile the full range against merged PRs, direct commits, co-authors and linked issues, reviews and tests. Include docs and community work. Check reverts, excluded categories and silent cherry-picks. Keep contributors whose work helped, describe reverted work accurately and omit claims that a reverted feature shipped. If sources are incomplete, identify the gap before calling the list complete.
4. Account for each change in that range once against the notes. Point to a user-facing entry, a grouped entry, or a concrete reason for omission. A reverted feature can still deserve thanks. Keep unresolved changes and missing credit visible to the release owner. Reuse the same inventory for the final rendered comparison. If the target moves, reconcile the delta before publishing.
5. Group by verified person, combine roles, preserve the project's first-contribution section when supported and check any first-time claim against prior history. Respect opt-outs, anonymity, security embargoes and the publication boundary. Leave private identities and links out. Use unquoted, verified @mentions in the final Markdown. GitHub [builds the release avatar list from mentions](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository), so check the entire body for unintended mentions. Keep handles out of code spans in real notes.

Synthetic example for an actual release, with fictional handles and numbers.

```markdown
## Fixes

- Offline exports now keep their contents when sync is disabled. #84

## Thanks

- @nora isolated the failure with sync disabled and confirmed the fix on Linux. #71
- @alex fixed the export and @lee added the regression test. #84
- @sam caught the empty-file case during review. #84
```

Adapt this to the existing notes. If a PR line already gives someone clear credit, avoid a second identical thank-you. Keep any full changelog link. When publication is authorized, read back the release URL, tag, target, publication state, rendered mentions and contributor list. A draft cannot prove the published avatars. A release thank-you cannot repair a missing commit author.
