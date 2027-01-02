#!/usr/bin/env python3
"""Refresh only the pstack source family and record its historical overrides."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from cursor_pstack_family import current_inventory, same_content


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "sources/cursor-plugins"


def git(upstream: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(upstream), *args], text=True).strip()


def digest(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def refresh(upstream: Path, base: Path = BASE, root: Path = ROOT, *, refresh_native_profiles: bool = False) -> dict:
    if git(upstream, "status", "--porcelain", "--untracked-files=all", "--ignored", "--", "pstack"):
        raise ValueError("pstack upstream checkout is dirty; refresh requires committed source")
    source_commit = git(upstream, "rev-parse", "HEAD")
    full = json.loads((base / "full-tree.json").read_text())
    baseline_commit = full["commit"]
    current = current_inventory(upstream)
    current = {path: {**record, "source_commit": source_commit} for path, record in current.items()}
    coverage = json.loads((base / "agent-coverage.json").read_text())
    for path, profile in coverage["agents"].items():
        if path.startswith("pstack/") and current.get(path, {}).get("sha256") != profile["source_sha256"]:
            if not refresh_native_profiles:
                raise ValueError("changed native profile requires explicit adaptation review: " + path)
    baseline_family = {path: value for path, value in full["files"].items() if path.startswith("pstack/")}
    overrides = {
        path: {
            "baseline": ({**baseline_family[path], "source_commit": baseline_commit} if path in baseline_family else None),
            "current": current.get(path),
        }
        for path in sorted(set(baseline_family) | set(current))
        if not same_content(baseline_family.get(path), current.get(path))
    }

    selected = json.loads((base / "manifest.json").read_text())
    forward_only_paths = {
        entry["path"]
        for entry in selected["skills"]
        if entry.get("family") == "pstack" and entry["path"] not in current
    }

    tree = base / "upstream-tree" / "pstack"
    upstream_preserved_dirs = {}
    if tree.exists() and forward_only_paths:
        for path in forward_only_paths:
            skill_rel = Path(path).parent.relative_to("pstack")
            src = tree / skill_rel
            if src.is_dir():
                backup = Path(tempfile.mkdtemp(prefix=".pstack-forward-upstream-"))
                shutil.copytree(src, backup / skill_rel.name)
                upstream_preserved_dirs[skill_rel] = backup / skill_rel.name
    if tree.exists():
        shutil.rmtree(tree)
    tree.mkdir(parents=True)
    for name, record in current.items():
        source = upstream / name
        target = base / "upstream-tree" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        target.chmod(0o755 if record["mode"] == "100755" else 0o644)
    for skill_rel, backup in upstream_preserved_dirs.items():
        dest = tree / skill_rel
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(backup, dest)
        shutil.rmtree(backup.parent)

    snapshot = base / "snapshot" / "pstack"
    preserved_dirs = {}
    if snapshot.exists() and forward_only_paths:
        for path in forward_only_paths:
            skill_rel = Path(path).parent.relative_to("pstack")
            src = snapshot / skill_rel
            if src.is_dir():
                backup = Path(tempfile.mkdtemp(prefix=".pstack-forward-skill-"))
                shutil.copytree(src, backup / skill_rel.name)
                preserved_dirs[skill_rel] = backup / skill_rel.name
    if snapshot.exists():
        shutil.rmtree(snapshot)
    known_skills = {entry["path"] for entry in selected["skills"]}
    pending_path = base / "unadmitted-skills.json"
    pending = json.loads(pending_path.read_text()) if pending_path.exists() else {"schema_version": 1, "skills": {}}
    unadmitted = {path: record for path, record in pending["skills"].items() if not path.startswith("pstack/")}
    unadmitted.update({
        path: {"state": "pending_review", "sha256": record["sha256"], "source_commit": source_commit}
        for path, record in current.items()
        if path.endswith('/SKILL.md') and path not in known_skills
    })
    excluded_directories = {str(Path(path).parent) for path in unadmitted if path.startswith("pstack/")}
    def ignore_unadmitted(directory, names):
        parent = Path(directory).relative_to(tree).as_posix()
        return [name for name in names if (Path('pstack') / parent / name).as_posix() in excluded_directories]
    shutil.copytree(tree, snapshot, ignore=ignore_unadmitted)
    for skill_rel, backup in preserved_dirs.items():
        dest = snapshot / skill_rel
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(backup, dest)
        shutil.rmtree(backup.parent)
    write_json(base / 'unadmitted-skills.json', {"schema_version": 1, "skills": unadmitted})
    ledger = {
        "schema_version": 1,
        "family": "pstack",
        "baseline_commit": baseline_commit,
        "source_commit": source_commit,
        "files": current,
        "overrides": overrides,
    }
    write_json(base / "family-refresh.json", ledger)

    manifest_path = base / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    entries = [entry for entry in manifest["skills"] if entry.get("family") == "pstack"]
    source_refresh_note = "Reviewed source refresh; prior runtime and fixture evidence predates this refresh."
    for entry in entries:
        path = entry["path"]
        if path not in current:
            continue
        directory = upstream / Path(path).parent
        entry["files"] = {
            file.relative_to(directory).as_posix(): digest(file)
            for file in sorted(directory.rglob("*"))
            if file.is_file() and not file.is_symlink()
        }
        for relative in entry["files"]:
            source = directory / relative
            if not source.is_file():
                raise ValueError(f"pstack manifest support file is missing upstream: {source.relative_to(upstream)}")
            entry["files"][relative] = digest(source)
        previous_commit = entry.get("source_commit")
        entry["source_commit"] = source_commit
        availability = entry.get("availability", "").strip()
        if previous_commit != source_commit and path not in {
            "pstack/skills/create-formal-verification-skill/SKILL.md",
            "pstack/skills/maintain-formal-verification-skill/SKILL.md",
        } and source_refresh_note not in availability:
            entry["availability"] = "; ".join(part for part in (availability.rstrip(";. "), source_refresh_note) if part)
        license_path = entry.get("license_path")
        if license_path:
            license_source = upstream / license_path
            if not license_source.is_file():
                raise ValueError(f"pstack license is missing upstream: {license_path}")
            entry["license_sha256"] = digest(license_source)
        for profile in entry.get("native_agent_profiles", []):
            source = current.get(profile["pinned_source_path"])
            if source is None:
                raise ValueError(f"pstack native profile source is missing: {profile['pinned_source_path']}")
            profile["pinned_source_sha256"] = source["sha256"]
            profile["pinned_source_commit"] = source_commit

    documents = manifest.setdefault("documentation_files", {})
    prior_documents = documents.copy()
    documents.clear()
    doc_paths = {"pstack/README.md"} | {path for path in current if path.startswith("pstack/docs/")}
    for path in sorted(doc_paths):
        if path not in current:
            continue
        metadata = prior_documents.get(path, {})
        documents[path] = {
            **metadata,
            "sha256": current[path]["sha256"],
            "source_commit": source_commit,
            "relationship": metadata.get("relationship", "upstream Pstack reference; not native runtime instructions"),
        }
        if path.startswith("pstack/docs/guide/"):
            documents[path]["related_skills"] = ["cursor-poteto-help"]

    for path, record in manifest.get("support_files", {}).items():
        if path.startswith("pstack/") and path in current:
            record["sha256"] = current[path]["sha256"]
            record["source_commit"] = source_commit
    manifest["pstack_upstream_commit"] = source_commit
    write_json(manifest_path, manifest)

    additions_path = base / "additions.json"
    if additions_path.exists():
        additions = json.loads(additions_path.read_text())
        for path, record in additions["files"].items():
            if path.startswith("pstack/"):
                if path not in current:
                    continue
                record.update(current[path])
                record["source_commit"] = source_commit
        write_json(additions_path, additions)

    coverage_path = base / "agent-coverage.json"
    coverage = json.loads(coverage_path.read_text())
    for path, record in coverage["agents"].items():
        if path.startswith("pstack/"):
            if path not in current:
                raise ValueError(f"pstack agent source is missing upstream: {path}")
            record["source_sha256"] = current[path]["sha256"]
            record["source_commit"] = source_commit
            asset = root / record["asset_path"]
            checker_spec = __import__("importlib.util").util.spec_from_file_location(
                "native_agent_profile_check", root / "scripts/check-native-agent-profiles.py"
            )
            checker = __import__("importlib.util").util.module_from_spec(checker_spec)
            checker_spec.loader.exec_module(checker)
            name = asset.stem
            native_descriptions = {
                "poteto-agent": "Native Codex delegate for code-writing and helper tasks during a `cursor-poteto-mode` run. Use as a delegate, not as the playbook runner. The parent owns scope and every subagent spawn.",
                "comment-sicko": "A deranged comment-hater that savors deletion and condemns workaround code.",
            }
            instructions = checker.adapted_body(name, (upstream / path).read_text())
            asset.write_text(
                f'name = {json.dumps(name)}\n'
                f'description = {json.dumps(native_descriptions[name])}\n'
                f'developer_instructions = {json.dumps(instructions, ensure_ascii=False)}\n'
            )
            record["asset_sha256"] = digest(asset)
    write_json(coverage_path, coverage)

    return {"source_commit": source_commit, "files": len(current), "overrides": len(overrides), "skills": sum(path.endswith("/SKILL.md") for path in current)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--refresh-native-profiles", action="store_true", help="apply the separately reviewed native role adaptation")
    args = parser.parse_args()
    print(json.dumps(refresh(args.upstream.resolve(), refresh_native_profiles=args.refresh_native_profiles), indent=2))
