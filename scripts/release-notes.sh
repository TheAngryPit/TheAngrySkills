#!/usr/bin/env bash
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
  if ! git cat-file -e "${tag}:${dir}/SKILL.md" 2>/dev/null; then
    echo "- removed: \`${dir}\`"
  elif ! git cat-file -e "${prev}:${dir}/SKILL.md" 2>/dev/null; then
    echo "- added: \`${dir}\`"
  else
    echo "- changed: \`${dir}\`"
  fi
done < <({
  { git ls-tree -r --name-only "$prev"; git ls-tree -r --name-only "$tag"; } | awk '/^skills\/.*\/SKILL\.md$/ { sub(/\/SKILL\.md$/, ""); print "S\t" $0 }'
  git diff --no-renames --name-only "$prev" "$tag" | awk '/^skills\// { print "P\t" $0 }'
} | awk -F'\t' '
  $1 == "S" { skill[$2] = 1; next }
  {
    n = split($2, parts, "/"); dir = parts[1]; best = ""
    for (i = 2; i < n; i++) { dir = dir "/" parts[i]; if (dir in skill) best = dir }
    if (best == "" && n >= 4) best = parts[1] "/" parts[2] "/" parts[3]
    if (best != "") print best
  }' | sort -u)
[ "$found" = 1 ] || echo "No skill changes."
