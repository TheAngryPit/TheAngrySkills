#!/usr/bin/env bash
# Install smoke: installs one skill with the published installer into an empty home and requires the
# installed copy to match this checkout byte for byte. The installer is pointed at the commit the
# checkout resolved, never at the ref name: it prefers a branch over a tag of the same name and reads
# the slash in a ref such as feature/x as the start of a subpath.
# usage: install-smoke.sh REF    (run inside a checkout of REF; env: GITHUB_REPOSITORY SKILLS_CLI SKILL SKILL_DIR)
set -euo pipefail

ref="${1:?usage: install-smoke.sh REF}"
: "${GITHUB_REPOSITORY:?}" "${SKILLS_CLI:?}" "${SKILL:?}" "${SKILL_DIR:?}"

[[ "$ref" =~ ^[A-Za-z0-9._/+-]+$ && "$ref" != -* ]] || { echo "unexpected ref: ${ref}" >&2; exit 2; }

root="$(git rev-parse --show-toplevel)"
cd "$root"
commit="$(git rev-parse --verify 'HEAD^{commit}')"
if [[ "$ref" =~ ^[0-9a-f]{40}$ && "$ref" != "$commit" ]]; then
  echo "checked out ${commit}, not the requested commit ${ref}" >&2
  exit 1
fi
echo "installing ${ref} as commit ${commit}"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export HOME="$work/home" CODEX_HOME="$work/home/.codex"
mkdir -p "$HOME" "$work/cwd"
cd "$work/cwd"

url="https://github.com/${GITHUB_REPOSITORY}/tree/${commit}"
npx --yes "$SKILLS_CLI" add "$url" --list | tee list.txt
grep -F -q "$SKILL" list.txt
npx --yes "$SKILLS_CLI" add "$url" --skill "$SKILL" --agent codex --global --yes

installed="$HOME/.agents/skills/$SKILL"
test -f "$installed/SKILL.md"
diff -r "$installed" "$root/$SKILL_DIR"
echo "installed ${SKILL} from ${commit} matches ${SKILL_DIR}"
