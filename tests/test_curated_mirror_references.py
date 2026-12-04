import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "mirror-references.mjs"
LOOPER_ENTRIES = [
    {"directory": "looper", "upstreamName": "looper", "destinationName": "looper-looper"},
    {"directory": "maintainability-review", "upstreamName": "maintainability-review", "destinationName": "looper-maintainability-review"},
    {"directory": "pr-takeover", "upstreamName": "pr-takeover", "destinationName": "looper-pr-takeover"},
]


def call(function: str, *arguments):
    program = (
        f"import * as m from {json.dumps(MODULE.as_uri())};"
        "const [name, args] = JSON.parse(process.argv[1]);"
        "if (name === 'rewrite') {"
        "  const [entries, options, text] = args;"
        "  console.log(JSON.stringify(m.referenceRewriter(m.referenceMappings(entries), options)(text)));"
        "} else {"
        "  console.log(JSON.stringify(m[name](...args)));"
        "}"
    )
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", program, json.dumps([function, list(arguments)])],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def rewrite(text: str, entries=LOOPER_ENTRIES, **options) -> str:
    return call("rewrite", entries, options, text)


def test_sibling_path_is_prefixed_exactly_once():
    text = "Install under `.agents/skills/maintainability-review/` or `~/.claude/skills/looper/`."
    assert rewrite(text) == (
        "Install under `.agents/skills/looper-maintainability-review/` or `~/.claude/skills/looper-looper/`."
    )


def test_hyphen_is_not_a_name_boundary():
    assert rewrite("skills/looper-pr-takeover/SKILL.md and skills/looper-x") == (
        "skills/looper-pr-takeover/SKILL.md and skills/looper-x"
    )


def test_absolute_upstream_urls_are_never_rewritten():
    text = (
        "read https://raw.githubusercontent.com/nexu-io/looper/main/skills/pr-takeover/SKILL.md "
        "then [routing](https://github.com/o/r/blob/main/skills/looper/references/a.md) and skills/pr-takeover/"
    )
    assert rewrite(text) == (
        "read https://raw.githubusercontent.com/nexu-io/looper/main/skills/pr-takeover/SKILL.md "
        "then [routing](https://github.com/o/r/blob/main/skills/looper/references/a.md) and skills/looper-pr-takeover/"
    )


def test_named_references_rewrite_once_and_skip_urls():
    entries = [
        {"directory": "review-animations", "upstreamName": "review-animations", "destinationName": "emil-review-animations"},
        {"directory": "animate", "upstreamName": "animate", "destinationName": "emil-animate"},
    ]
    text = "Use `review-animations`, then review-animations, `animate` and ../animate/SKILL.md; https://x.dev/review-animations"
    assert rewrite(text, entries, rewriteNamedReferences=True) == (
        "Use `emil-review-animations`, then emil-review-animations, `emil-animate` and ../emil-animate/SKILL.md; "
        "https://x.dev/review-animations"
    )


def test_one_source_name_cannot_map_to_two_published_names():
    entries = [
        {"directory": "a", "upstreamName": "shared", "destinationName": "p-a"},
        {"directory": "shared", "upstreamName": "b", "destinationName": "p-b"},
    ]
    with pytest.raises(RuntimeError, match="ambiguous_reference_mapping shared"):
        call("referenceMappings", entries)


def test_links_that_leave_the_skill_are_pinned_to_the_recorded_commit(tmp_path):
    checkout = tmp_path / "checkout"
    (checkout / "docs").mkdir(parents=True)
    (checkout / "docs" / "configuration.md").write_text("docs\n")
    (checkout / "tools" / "integrations").mkdir(parents=True)
    commit = "3435f256153a4d41506856809ef0b4f98b321019"
    text = (
        "[cfg](../../docs/configuration.md#reviewer-skills) "
        "[tools](../../tools/integrations) "
        "[sibling](../pr-takeover/SKILL.md) "
        "[own](references/plane.md) "
        "[outside](../../../../etc/passwd)"
    )
    pinned = call("pinEscapingLinks", text, {
        "checkout": str(checkout),
        "fileRepoPath": "skills/maintainability-review/README.md",
        "skillRepoPath": "skills/maintainability-review",
        "siblingRepoPaths": ["skills/maintainability-review", "skills/pr-takeover"],
        "repository": "https://github.com/nexu-io/looper.git",
        "commit": commit,
    })
    assert pinned == (
        f"[cfg](https://github.com/nexu-io/looper/blob/{commit}/docs/configuration.md#reviewer-skills) "
        f"[tools](https://github.com/nexu-io/looper/tree/{commit}/tools/integrations) "
        "[sibling](../pr-takeover/SKILL.md) "
        "[own](references/plane.md) "
        "[outside](../../../../etc/passwd)"
    )


def test_check_names_compounded_paths_altered_urls_and_dangling_escapes(tmp_path):
    skill = tmp_path / "mirrors-looper" / "looper-looper"
    skill.mkdir(parents=True)
    source = {
        "prefix": "looper-",
        "source_root": "skills",
        "repository": "https://github.com/nexu-io/looper.git",
    }
    text = (
        "skills/looper-looper-looper/ "
        "https://raw.githubusercontent.com/nexu-io/looper/main/skills/looper-looper-looper-pr-takeover/SKILL.md "
        "[docs](../../docs/plane-provider.md) "
        "skills/looper-pr-takeover/ skills/looper-unrelated-upstream-name "
        "https://raw.githubusercontent.com/nexu-io/looper/main/skills/pr-takeover/SKILL.md"
    )
    program = (
        f"import {{ contentFailures }} from {json.dumps(MODULE.as_uri())};"
        "const [text, context] = JSON.parse(process.argv[1]);"
        "context.publishedNames = new Set(context.publishedNames);"
        "context.upstreamDirectories = new Set(context.upstreamDirectories);"
        "console.log(JSON.stringify(contentFailures(text, context)));"
    )
    context = {
        "label": "looper/looper-looper/SKILL.md",
        "source": source,
        "publishedNames": [entry["destinationName"] for entry in LOOPER_ENTRIES],
        "upstreamDirectories": [entry["directory"] for entry in LOOPER_ENTRIES],
        "fileDirectory": str(skill),
        "skillDirectory": str(skill),
        "markdown": True,
    }
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", program, json.dumps([text, context])],
        check=True,
        capture_output=True,
        text=True,
    )
    failures = json.loads(result.stdout)
    assert failures == [
        "looper/looper-looper/SKILL.md: upstream URL names a published path: "
        "https://raw.githubusercontent.com/nexu-io/looper/main/skills/looper-looper-looper-pr-takeover/SKILL.md",
        "looper/looper-looper/SKILL.md: rewritten path names no published skill: skills/looper-looper-looper",
        "looper/looper-looper/SKILL.md: link escapes the skill and resolves nowhere: ../../docs/plane-provider.md",
    ]
