import { existsSync, readFileSync, readdirSync } from "node:fs";
import path from "node:path";

export const NOTICE_FILE = "LICENSE-NOTICE.md";

function repositorySlug(repository) {
  return repository.replace(/^https:\/\/github\.com\//, "").replace(/\.git$/, "");
}

export function licenseNotice(source, checkout, commit) {
  const declared = source.license_notice;
  if (!declared) return null;
  const { statement_file: file, statement, license } = declared;
  if (!file || !statement || !license || path.isAbsolute(file) || file.split(/[\\/]/).includes("..")) {
    throw new Error(`${source.id}: license_notice needs statement_file, statement and license`);
  }
  const statementPath = path.join(checkout, file);
  if (!existsSync(statementPath) || !readFileSync(statementPath, "utf8").includes(statement)) {
    throw new Error(`${source.id}: license statement not found in ${file} at ${commit}; review the upstream license`);
  }
  const slug = repositorySlug(source.repository);
  const quoted = statement.split("\n").map((line) => (line ? `> ${line}` : ">")).join("\n");
  return `# License notice\n\n` +
    `Upstream: https://github.com/${slug}\n` +
    `Commit: ${commit}\n` +
    `License: ${license}\n\n` +
    `The upstream repository has no LICENSE file at this commit. Its ${file} states the license:\n\n` +
    `${quoted}\n\n` +
    `Statement: https://github.com/${slug}/blob/${commit}/${file}\n\n` +
    `Upstream states no copyright holder or year, so this notice gives none.\n`;
}

export function licenseFailures(label, skillDirectory, commit) {
  const licenses = readdirSync(skillDirectory).filter((name) => /^LICENSE/.test(name));
  if (!licenses.length) return [`${label}: no license file`];
  if (!licenses.includes(NOTICE_FILE)) return [];
  const notice = readFileSync(path.join(skillDirectory, NOTICE_FILE), "utf8");
  return notice.includes(`Commit: ${commit}\n`) && notice.includes(`/blob/${commit}/`)
    ? []
    : [`${label}: license notice does not cite the mirrored commit ${commit}`];
}
