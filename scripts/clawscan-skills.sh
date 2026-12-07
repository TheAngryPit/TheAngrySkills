#!/usr/bin/env bash
# Advisory ClawScan of skill directories, one run per skill, keyless scanners only (no API keys, no judge).
# Each skill is copied without its tests/ folders and scanned alone: a whole-folder run aborts on a skill
# that ships two plugin manifests.
# Keyless is enforced here, not trusted to the caller's shell: ClawScan 0.4.0 has no --no-llm flag (it
# exits "Unknown argument") and runs skillspector in LLM mode whenever a provider key is in its environment,
# and cisco turns on its own analyzers from other variables, so each scan gets a near-empty environment.
# OUT_DIR must not exist or must be empty; it is never replaced. Input is validated before it is touched.
# usage: clawscan-skills.sh OUT_DIR [SKILL_DIR...]    (no SKILL_DIR: every skill under skills/)
set -euo pipefail

CLAWSCAN_VERSION="0.4.0"
CLAWSCAN_IMAGE="ghcr.io/openclaw/clawscan-runtime@sha256:72c4c360b8761d190a60d873528c9e72748cc5a32b907e8dd51d30e7ca37ab53"
JOBS="${CLAWSCAN_JOBS:-4}"

root="$(git rev-parse --show-toplevel)"
cd "$root"

out="${1:?usage: clawscan-skills.sh OUT_DIR [SKILL_DIR...]}"
shift
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

if [ "$#" -gt 0 ]; then
  for dir in "$@"; do
    [[ "$dir" =~ ^skills/[A-Za-z0-9._/-]+$ && "$dir" != *..* && -f "$dir/SKILL.md" ]] || { echo "not a skill directory: ${dir}" >&2; exit 2; }
  done
  printf '%s\n' "$@" > "$work/skills.txt"
else
  # every directory holding a SKILL.md, except those nested inside another skill
  git ls-files -- ':(glob)skills/**/SKILL.md' | sed 's#/SKILL.md$##' | sort | awk '
    { all[NR] = $0 }
    END {
      for (i = 1; i <= NR; i++) {
        nested = 0
        n = split(all[i], parts, "/")
        prefix = parts[1]
        for (j = 2; j < n; j++) { prefix = prefix "/" parts[j]; if (prefix in seen) nested = 1 }
        seen[all[i]] = 1
        if (!nested) print all[i]
      }
    }' > "$work/skills.txt"
fi
total="$(wc -l < "$work/skills.txt" | tr -d ' ')"
[ "$total" -gt 0 ] || { echo "no skills found" >&2; exit 2; }

if [ -e "$out" ] && { [ ! -d "$out" ] || [ -n "$(ls -A "$out")" ]; }; then
  echo "output path exists and is not an empty directory, refusing to replace it: ${out}" >&2
  exit 2
fi
mkdir -p "$out"
out="$(cd "$out" && pwd)"

keyless() {
  local pass=(PATH="$PATH" HOME="$HOME") name
  for name in TMPDIR LANG LC_ALL DOCKER_HOST DOCKER_CONFIG DOCKER_CONTEXT XDG_RUNTIME_DIR SSL_CERT_FILE SSL_CERT_DIR; do
    [ -z "${!name:-}" ] || pass+=("$name=${!name}")
  done
  env -i "${pass[@]}" "$@"
}
export -f keyless

tools="$work/tools"
keyless npm install --prefix "$tools" --no-audit --no-fund "@openclaw/clawscan@${CLAWSCAN_VERSION}" >/dev/null
export CLAWSCAN_BIN="$tools/node_modules/.bin/clawscan"
keyless "$CLAWSCAN_BIN" --version

export CLAWSCAN_IMAGE out work
scan_one() {
  local dir="$1" slug target
  slug="${dir#skills/}"
  slug="${slug//\//__}"
  target="$work/targets/$slug/$(basename "$dir")"
  mkdir -p "$target" "$out/$slug"
  tar -C "$dir" --exclude=tests --exclude=__tests__ -cf - . | tar -C "$target" -xf -
  keyless "$CLAWSCAN_BIN" "$target" --scanner skillspector --scanner cisco \
    --sandbox docker --sandbox-image "$CLAWSCAN_IMAGE" \
    --output "$out/$slug/artifact.json" > "$out/$slug/stdout.txt" 2>&1 || true
  # a scanner calling its own run incomplete (partial coverage) is a finding, not a crash
  [ -s "$out/$slug/artifact.json" ] || echo "$dir" >> "$out/failed.txt"
}
export -f scan_one

xargs -P "$JOBS" -I{} bash -c 'scan_one "$1"' _ {} < "$work/skills.txt"

{
  printf 'skill\trun\tcisco_max\tcisco_findings\tskillspector\tskillspector_issues\tcoverage_percent\n'
  while IFS= read -r dir; do
    slug="${dir#skills/}"
    slug="${slug//\//__}"
    if [ -s "$out/$slug/artifact.json" ]; then
      jq -r --arg dir "$dir" '[
        $dir,
        (.status // "unknown"),
        (.scanners.cisco.raw.max_severity // "-"),
        (.scanners.cisco.raw.findings | length),
        (.scanners.skillspector.raw.risk_assessment.recommendation // "-"),
        (.scanners.skillspector.raw.issues | length),
        (.scanners.skillspector.raw.analysis_completeness.coverage_percent // "-")
      ] | map(tostring) | join("\t")' "$out/$slug/artifact.json"
    else
      printf '%s\tno-result\t-\t-\t-\t-\t-\n' "$dir"
    fi
  done < "$work/skills.txt"
} > "$out/summary.tsv"

failed=0
[ ! -f "$out/failed.txt" ] || failed="$(wc -l < "$out/failed.txt" | tr -d ' ')"
incomplete="$(tail -n +2 "$out/summary.tsv" | awk -F'\t' '$2 != "completed"' | wc -l | tr -d ' ')"

{
  echo "### ClawScan (advisory; keyless scanners: skillspector without provider keys, cisco)"
  echo
  echo "Scanned ${total} skills. ${incomplete} runs were incomplete (a scanner reported partial coverage or an error), ${failed} produced no result. Nothing gates on this."
  echo
  echo "| skill | run | cisco max | cisco findings | skillspector | skillspector issues | coverage % |"
  echo "|---|---|---|---|---|---|---|"
  tail -n +2 "$out/summary.tsv" | awk -F'\t' '($2 != "completed" || $3 ~ /^(CRITICAL|HIGH|MEDIUM)$/ || ($5 != "SAFE" && $5 != "-")) && ++shown <= 80 {
    printf "| `%s` | %s | %s | %s | %s | %s | %s |\n", $1, $2, $3, $4, $5, $6, $7 }'
} > "$out/summary.md"

cat "$out/summary.md"
[ "$failed" -eq 0 ] || { echo "no result for:" >&2; cat "$out/failed.txt" >&2; exit 1; }
