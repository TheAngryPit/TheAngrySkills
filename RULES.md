# Rules and what enforces them

The working rules for TheAngrySkills. A rule lives at the highest level that holds it: architecture first, then a CI check whose error names the fix, then a test. Prose is last.

Locally: `python -m pytest -q tests skills/engineering/video-frame-review/tests/test_sampling.py`, `scripts/theangry-skills.mjs check --root skills --profile shared`, `python scripts/security-gate.py skills`. CI runs the same in `.github/workflows/skill-stack-ci.yml`.

Before a release: `scripts/release-checks.sh --tag vX.Y.Z` refuses a dirty tree, runs the same checks, and creates the tag; you push it. Advisory scan of a few skills: `scripts/clawscan-skills.sh /tmp/report skills/core/proof-orchestrator` (needs Docker; the report directory must be new or empty).

## Rules

| # | Rule | Enforced by | Failed on |
|---|---|---|---|
| R1 | Every bot PR gets Skill stack CI on its exact head, run from the trusted `main` definition. | `sync-curated-mirrors.yml` and `review-matt-cursor-upstreams.yml` dispatch `skill-stack-ci.yml` with `target_sha`. Test: `test_scheduled_workflow_is_review_only_and_scoped_to_two_batches` | 2026-12-04: #189 sat with 0 checks, because PRs opened with the Actions token never start `pull_request` workflows. Fixed in #193 |
| R2 | CI requires a complete skill catalog scan. An owned `blocked_malicious` or `quarantine` verdict fails CI; findings from successfully scanned mirrors are report-only. | Check: `scripts/security-gate.py` in Skill stack CI. Tests: `tests/test_security_gate.py` | Until 2026-12-04 the scan ran with `\|\| true`, so a blocked verdict never failed CI; the first gate also passed an empty catalog marked `blocked_unscannable` |
| R3 | Workflows start only for the owner, `github-actions[bot]`, the Codex connector and Dependabot. | Repo Actions policy #22775 (`restrict_actions_actors`, `restrict_action_events`) | 2026-12-02: GitHub's new default blocked `pull_request_target`, so the Codex review gate hit `startup_failure`; then the first policy left out the Codex connector |
| R4 | A bot upstream PR merges only after an authenticated Codex review of its current head. | Required check `Codex review gate` on `main` (`codex-review-gate.yml`) | n/a |
| R5 | Internal reports and scratch work stay out of the repo. Only `reports/upstream-updates/` is tracked. | `.gitignore` (`reports/*`, `!reports/upstream-updates/`, `.scratch/`) | 81 report and scratch files removed in #192 |
| R6 | CodeQL scans the languages the repo ships (actions, javascript-typescript, python) after every push to `main` and weekly. It never runs on a PR, so it is not a merge gate. | Check: `.github/workflows/codeql.yml` (results in the Security tab) | n/a, added 2026-12-07 |
| R7 | The published install path works: `npx skills add` of this repo at the commit a ref resolves to, into an empty home, installs `proof-orchestrator` for Codex byte for byte. The installer gets the commit SHA, never the ref name. Weekly, on demand, and at every release tag. Never per PR. | Check: `.github/workflows/install-smoke.yml` running `scripts/install-smoke.sh` (`--list`, install, `diff -r` against the checkout). Tests: `tests/test_release_scripts.py` (a `feature/x` branch, a `v1.2.3+build.7` tag, refused refs, a checkout that is not the requested SHA) | 2026-12-07 review: the installer prefers a branch over a tag of the same name and reads `feature/x` as ref `feature` plus subpath `x`, and the smoke refused a `+` the release helper accepts |
| R8 | A release is a `v*` tag on a commit that is on `main`, installs from the tag's commit SHA (`release.yml` passes `github.sha`), passes the repo checks on a clean tree in a read-only job, is published by a separate write job that first rechecks the tag still points at the verified commit, and its notes give the install URL at that commit SHA, never the tag name, and list the skills added, changed and removed since the previous tag. A dirty tree is refused before and after the checks. Every tag `release-checks.sh` accepts also installs in the smoke. | Check: `.github/workflows/release.yml`, `scripts/release-checks.sh`, `scripts/release-notes.sh`. Tests: `tests/test_release_scripts.py` (a branch named like the tag, for the smoke and for the notes install URL, every accepted tag shape, a pack folder without its own SKILL.md) | 2026-12-07 review: `release.yml` passed the tag name, so a branch of the same name was tested and installed and the smoke went green on the wrong commit; second review: the published notes still linked `/tree/<tag>`, which installs that branch |
| R9 | Skill safety scanners run weekly as advice, one run per skill, keyless only (skillspector in its no-LLM mode, cisco; no API key, no judge). The npm bootstrap, the version check and every scanner process get a near-empty environment, because ClawScan 0.4.0 has no `--no-llm` flag and switches skillspector to LLM mode when a provider key is present. The output directory is validated first and never replaced: it must not exist or be empty. A finding never blocks anything; the gate for owned skills stays R2. | Check: `.github/workflows/clawscan.yml` (`continue-on-error`, never a PR check), `scripts/clawscan-skills.sh`. Tests: `tests/test_release_scripts.py` (a missing skill, a non-empty output directory, provider keys in the caller's environment for the scan, the bootstrap and the version check; 600 flagged skills still exit 0 with an 80-row summary, a malformed scanner result is listed as unparseable) | 2026-12-07 review: a missing skill deleted the caller's output directory before the input was checked, and provider keys in the caller's shell reached the scanners; second review: the npm bootstrap and `--version` still ran with the caller's environment; third review: `head -n 80` under pipefail exited 141 on a long summary |
| R10 | A PR merges only with a green `Validate skill stack` on its head, bot PRs included. | Required check `Validate skill stack` on `main`. Trusted dispatches post that status on the exact head (`skill-stack-ci.yml`). Test: `tests/test_required_ci_status.py` | 2026-12-04: #188 merged while its head's Skill stack CI was failing, because only `Codex review gate` was required |

## Exceptions

None. An exception needs a reason, an expiry date and the owner's approval.

## Seen once

A failure seen once is written here. The second time it gets a check.

- 2026-12-04: personal names and handles in tracked files (removed in #192). No leak check exists yet.
- 2026-12-04: 9 Vercel mirror skills carry no LICENSE file.
- 2026-12-04: `scripts/theangry-skills.mjs security scan-root --json` read through a Python pipe stopped at about 64 KB; `scripts/security-gate.py` reads it from a file.
