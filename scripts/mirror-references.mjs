import { existsSync, statSync } from "node:fs";
import path from "node:path";

const URL_SPAN = /https?:\/\/[^\s<>"'`)\]]+/g;
const NAME_TAIL = "(?![A-Za-z0-9_-])";
const MARKDOWN_LINK = /\]\(([^)\s]+)((?:\s+"[^"]*")?)\)/g;
const MARKDOWN_FILE = /\.mdx?$/i;

function escapePattern(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export function referenceMappings(entries) {
  const mappings = new Map();
  for (const entry of entries) {
    for (const sourceName of new Set([entry.directory, entry.upstreamName])) {
      const existing = mappings.get(sourceName);
      if (existing !== undefined && existing !== entry.destinationName) {
        throw new Error(`ambiguous_reference_mapping ${sourceName} -> ${existing} | ${entry.destinationName}`);
      }
      mappings.set(sourceName, entry.destinationName);
    }
  }
  return mappings;
}

function alternation(names) {
  return [...names]
    .sort((a, b) => b.length - a.length || a.localeCompare(b))
    .map(escapePattern)
    .join("|");
}

export function referenceRewriter(mappings, { rewriteNamedReferences = false } = {}) {
  const names = [...mappings.keys()];
  const branches = [`(?<pathPrefix>skills/|\\.\\./|\\*/)(?<pathName>${alternation(names)})${NAME_TAIL}`];
  if (rewriteNamedReferences) {
    branches.push("`(?<codeName>" + alternation(names) + ")`");
    const hyphenated = names.filter((name) => name.includes("-"));
    if (hyphenated.length) {
      branches.push(`(?<![A-Za-z0-9_-])(?<bareName>${alternation(hyphenated)})${NAME_TAIL}`);
    }
  }
  const pattern = new RegExp(branches.join("|"), "g");
  const replace = (match, ...args) => {
    const groups = args.at(-1);
    if (groups.pathName !== undefined) return `${groups.pathPrefix}${mappings.get(groups.pathName)}`;
    if (groups.codeName !== undefined) return `\`${mappings.get(groups.codeName)}\``;
    return mappings.get(groups.bareName);
  };
  return (text) => outsideUrls(text, (segment) => segment.replace(pattern, replace));
}

function outsideUrls(text, transform) {
  let result = "";
  let last = 0;
  for (const match of text.matchAll(URL_SPAN)) {
    result += transform(text.slice(last, match.index)) + match[0];
    last = match.index + match[0].length;
  }
  return result + transform(text.slice(last));
}

function relativeTarget(target) {
  return !/^[a-z][a-z0-9+.-]*:/i.test(target) && !target.startsWith("#") && !target.startsWith("/");
}

function splitAnchor(target) {
  const index = target.indexOf("#");
  return index === -1 ? [target, ""] : [target.slice(0, index), target.slice(index)];
}

function insideDirectory(candidate, directory) {
  return candidate === directory || candidate.startsWith(`${directory}/`);
}

export function upstreamBlobUrl(repository, commit, repoPath, isDirectory) {
  const slug = repository.replace(/^https:\/\/github\.com\//, "").replace(/\.git$/, "");
  return `https://github.com/${slug}/${isDirectory ? "tree" : "blob"}/${commit}/${repoPath}`;
}

export function pinEscapingLinks(text, context) {
  const { checkout, fileRepoPath, skillRepoPath, siblingRepoPaths, repository, commit } = context;
  if (!MARKDOWN_FILE.test(fileRepoPath)) return text;
  return text.replace(MARKDOWN_LINK, (match, target, title) => {
    if (!relativeTarget(target)) return match;
    const [targetPath, anchor] = splitAnchor(target);
    if (!targetPath) return match;
    const resolved = path.posix.normalize(path.posix.join(path.posix.dirname(fileRepoPath), targetPath));
    if (resolved.startsWith("../") || insideDirectory(resolved, skillRepoPath)) return match;
    if (siblingRepoPaths.some((sibling) => insideDirectory(resolved, sibling))) return match;
    const absolute = path.join(checkout, ...resolved.split("/"));
    const isDirectory = existsSync(absolute) && statSync(absolute).isDirectory();
    const url = upstreamBlobUrl(repository, commit, resolved, isDirectory);
    return `](${url}${anchor}${title})`;
  });
}

function upstreamUrlPattern(repository) {
  const slug = escapePattern(repository.replace(/^https:\/\/github\.com\//, "").replace(/\.git$/, ""));
  return new RegExp(
    `https?://(?:github\\.com/${slug}/(?:blob|tree|raw)/[^/\\s]+|raw\\.githubusercontent\\.com/${slug}/[^/\\s]+)/([^\\s<>"'\`)\\]#?]+)`,
    "g",
  );
}

function derivesFromKnownName(name, prefix, publishedNames, upstreamDirectories) {
  let candidate = name;
  while (candidate.startsWith(prefix)) {
    candidate = candidate.slice(prefix.length);
    if (publishedNames.has(candidate) || upstreamDirectories.has(candidate)) return true;
  }
  return false;
}

export function contentFailures(text, context) {
  const { label, source, publishedNames, upstreamDirectories, fileDirectory, skillDirectory, markdown } = context;
  const failures = [];
  const prefix = escapePattern(source.prefix);
  for (const match of text.matchAll(upstreamUrlPattern(source.repository))) {
    const [root, segment] = match[1].split("/");
    if (root === source.source_root && segment?.startsWith(source.prefix) && !upstreamDirectories.has(segment)) {
      failures.push(`${label}: upstream URL names a published path: ${match[0]}`);
    }
  }
  const localPath = new RegExp(`(?:skills/|\\.\\./|\\*/)(${prefix}[A-Za-z0-9_-]*)${NAME_TAIL}`, "g");
  outsideUrls(text, (segment) => {
    for (const match of segment.matchAll(localPath)) {
      if (!publishedNames.has(match[1]) && derivesFromKnownName(match[1], source.prefix, publishedNames, upstreamDirectories)) {
        failures.push(`${label}: rewritten path names no published skill: ${match[0]}`);
      }
    }
    return segment;
  });
  if (markdown) {
    for (const match of text.matchAll(MARKDOWN_LINK)) {
      const [targetPath] = splitAnchor(match[1]);
      if (!targetPath || !relativeTarget(match[1])) continue;
      const resolved = path.resolve(fileDirectory, targetPath);
      if (insideDirectory(resolved, skillDirectory) || existsSync(resolved)) continue;
      failures.push(`${label}: link escapes the skill and resolves nowhere: ${match[1]}`);
    }
  }
  return failures;
}
