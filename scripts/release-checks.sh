#!/usr/bin/env bash
# Release gate. Refuses a dirty tree, runs the repo checks, refuses again if the checks dirtied the tree.
# With --tag vX.Y.Z it then creates an annotated tag at the checked HEAD. Pushing the tag is left to you.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

tag=""
if [ "${1:-}" = "--tag" ]; then
  tag="${2:?usage: release-checks.sh [--tag vX.Y.Z]}"
  [[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+([-+][0-9A-Za-z.-]+)?$ ]] || { echo "version must look like v1.2.3: ${tag}" >&2; exit 2; }
fi

require_clean() {
  local status
  status="$(git status --porcelain=v1 --untracked-files=all)"
  if [ -n "$status" ]; then
    echo "$1: working tree is not clean, release refused:" >&2
    echo "$status" >&2
    exit 1
  fi
}

require_clean "before checks"
head_before="$(git rev-parse HEAD)"

node --check scripts/theangry-skills.mjs
node --check scripts/sync-curated-mirrors.mjs
node --test scripts/hyperframes-validator/imports.test.mjs
node --check scripts/sync-hyperframes-mirror.mjs
node scripts/sync-curated-mirrors.mjs --check
node scripts/sync-hyperframes-mirror.mjs --check
python3 scripts/sync-matt-adaptations.py --check
python3 -m pytest -q tests skills/engineering/video-frame-review/tests/test_sampling.py
scripts/theangry-skills.mjs check --root skills --profile shared
python3 scripts/security-gate.py skills

require_clean "after checks"
[ "$(git rev-parse HEAD)" = "$head_before" ] || { echo "HEAD moved during the checks, release refused" >&2; exit 1; }

if [ -n "$tag" ]; then
  git tag -a -m "Release ${tag}" -- "$tag" "$head_before"
  echo "Created ${tag} at ${head_before}. Push it with: git push origin ${tag}"
fi
