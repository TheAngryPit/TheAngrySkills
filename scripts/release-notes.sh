#!/usr/bin/env bash
# Prints release notes for a tag: how to install, and the skills that changed since the previous v* tag.
set -euo pipefail

tag="${1:?usage: release-notes.sh TAG}"
repo="${GITHUB_REPOSITORY:-TheAngryPit/TheAngrySkills}"

sha="$(git rev-parse --verify --quiet "refs/tags/${tag}^{commit}")" || { echo "unknown tag: ${tag}" >&2; exit 1; }

prev="$(git describe --tags --abbrev=0 --match 'v*' "${tag}^" 2>/dev/null || true)"

echo "## Install"
echo
echo "Release ${tag} is commit \`${sha}\`."
echo
echo "\`npx skills add https://github.com/${repo}/tree/${sha} --skill <skill-name>\`"
echo
if [ -z "$prev" ]; then
  count="$(git ls-tree -r --name-only "$tag" | awk -F/ '$1=="skills" && $NF=="SKILL.md"' | wc -l | tr -d ' ')"
  echo "## Skills"
  echo
  echo "First tagged release, ${count} SKILL.md files."
  exit 0
fi

echo "## Skills changed since ${prev}"
echo
found=0
while IFS= read -r dir; do
  [ -n "$dir" ] || continue
  found=1
  if ! git cat-file -e "${tag}:${dir}" 2>/dev/null; then
    echo "- removed: \`${dir}\`"
  elif ! git cat-file -e "${prev}:${dir}" 2>/dev/null; then
    echo "- added: \`${dir}\`"
  else
    echo "- changed: \`${dir}\`"
  fi
done < <(git diff --no-renames --name-only "$prev" "$tag" | awk -F/ '$1=="skills" && NF>=4 {print $1"/"$2"/"$3}' | sort -u)
[ "$found" = 1 ] || echo "No skill changes."
