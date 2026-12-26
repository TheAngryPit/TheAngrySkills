"""Build the offline ClawHub edition from one reviewed Git revision."""
import argparse
import posixpath
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "SKILL.md": "hiveway/SKILL.md",
    "references/compare.md": "hiveway/references/compare.md",
    "references/decide.md": "hiveway/references/decide.md",
    "references/zoom-out.md": "zoom-out/SKILL.md",
    "references/aim-higher.md": "aim-higher/SKILL.md",
    "references/start-from-now.md": "start-from-now/SKILL.md",
    "scripts/review.py": "start-from-now/scripts/review.py",
    "references/review.md": "start-from-now/references/review.md",
    "references/decisions.md": "start-from-now/references/decisions.md",
}


def build(destination, revision):
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
        cwd=ROOT, text=True,
    ).strip()
    files = {
        target: subprocess.check_output(
            ["git", "show", f"{commit}:skills/engineering/{source}"], cwd=ROOT
        ) for target, source in FILES.items()
    }
    entry = files["SKILL.md"].decode()
    start = entry.index("Resolve the links")
    end = entry.index("Respect agent restrictions.", start)
    entry = (entry[:start] + "Use the bundled references with `skills_read` and "
             "`relativePath`. No separate skill installation or invocation is needed.\n\n"
             + entry[end:])
    files["SKILL.md"] = entry.encode()
    for page, targets in {
        "SKILL.md": ("zoom-out",),
        "references/compare.md": ("aim-higher",),
        "references/decide.md": ("start-from-now", "decisions", "review"),
    }.items():
        for name in targets:
            target = f"references/{name}.md"
            source = posixpath.relpath(FILES[target], posixpath.dirname(FILES[page]))
            link = f"({source})".encode()
            if files[page].count(link) != 1:
                raise ValueError(f"Missing or ambiguous reference in {page}: {source}")
            bundled = posixpath.relpath(target, posixpath.dirname(page))
            files[page] = files[page].replace(link, f"({bundled})".encode())
    start_guide = files["references/start-from-now.md"]
    if start_guide.count(b"(references/decisions.md)") != 1:
        raise ValueError("Expected one decision guide link in Start From Now")
    files["references/start-from-now.md"] = start_guide.replace(
        b"(references/decisions.md)", b"(decisions.md)"
    )
    files["references/start-from-now.md"] = files["references/start-from-now.md"].replace(
        b"(references/review.md)", b"(review.md)"
    ).replace(b"from this skill when available", b"from the Hiveway root when available")
    destination.mkdir()
    (destination / "scripts").mkdir()
    (destination / "references").mkdir()
    for target, content in files.items():
        (destination / target).write_bytes(content)
    return commit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--revision", default="HEAD")
    args = parser.parse_args()
    print(build(args.destination, args.revision))
