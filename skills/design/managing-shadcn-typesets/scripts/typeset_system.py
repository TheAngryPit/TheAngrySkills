#!/usr/bin/env python3
"""Validate, inspect, and materialize the approved shadcn/typeset registry."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS = SKILL_ROOT / "assets"
CATALOG_PATH = ASSETS / "presets.json"
PRESETS_CSS = ASSETS / "typeset-presets.css"
UPSTREAM_CSS = ASSETS / "typeset.css"
PROVENANCE_PATH = ASSETS / "provenance.json"
NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
VALUE_RE = re.compile(r"^[0-9]+(?:\.[0-9]+)?(?:px|em|rem|%)?$")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def project_typeset_css() -> bytes:
    upstream = UPSTREAM_CSS.read_bytes()
    slot_exclusions = b",\n        .typeset [data-slot],\n        .typeset [data-slot] *\n      )\n    ) {"
    before, found, rules = upstream.partition(slot_exclusions)
    contents, end, _ = rules.partition(b"\n  }\n")
    if not before or not found or not end:
        raise ValueError("review the nested Typeset scope against the updated upstream CSS")
    notice = (ASSETS / "LICENSE-shadcn.md").read_bytes()
    return b"/*!\n" + notice + b"*/\n" + upstream + (
        b"\n@layer components {\n"
        b"  @scope (.typeset [data-slot] .typeset) to ([data-slot]) {\n"
        b"    :where(:scope) *:not(:where(.not-typeset, [data-not-typeset], .not-typeset *, [data-not-typeset] *)) {"
        + contents
        + b"\n    }\n  }\n}\n"
    )


def validate_registry() -> list[str]:
    errors: list[str] = []
    catalog = load_json(CATALOG_PATH)
    provenance = load_json(PROVENANCE_PATH)
    css = PRESETS_CSS.read_text(encoding="utf-8")
    upstream = UPSTREAM_CSS.read_text(encoding="utf-8")
    names: set[str] = set()

    if catalog.get("registry_version") != provenance.get("registry_version"):
        errors.append("registry_version differs between presets and provenance")
    if ".typeset" not in upstream or "not-typeset" not in upstream:
        errors.append("upstream typeset.css is missing expected contract selectors")
    try:
        project_typeset_css()
    except ValueError as exc:
        errors.append(str(exc))

    for preset in catalog.get("presets", []):
        name = preset.get("name", "")
        if not NAME_RE.fullmatch(name):
            errors.append(f"invalid preset name: {name!r}")
        if name in names:
            errors.append(f"duplicate preset name: {name}")
        names.add(name)
        if preset.get("status") not in {"candidate", "approved", "deprecated"}:
            errors.append(f"invalid status for {name}")
        for key in ("size", "leading", "flow"):
            if not VALUE_RE.fullmatch(str(preset.get(key, ""))):
                errors.append(f"invalid {key} for {name}")
        if f".typeset-{name}" not in css:
            errors.append(f"missing CSS class for {name}")

    css_names = set(re.findall(r"\.typeset-([a-z][a-z0-9-]*)\s*\{", css))
    for name in sorted(css_names - names):
        errors.append(f"CSS class has no catalog entry: {name}")
    return errors


def cmd_validate(_: argparse.Namespace) -> int:
    errors = validate_registry()
    print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
    return 1 if errors else 0


def cmd_list(_: argparse.Namespace) -> int:
    print(json.dumps(load_json(CATALOG_PATH), indent=2))
    return 0


def choose_css_dir(project: Path, requested: str | None) -> Path:
    if requested:
        candidate = (project / requested).resolve()
        if project.resolve() not in (candidate, *candidate.parents):
            raise ValueError("css-dir escapes the project root")
        return candidate
    for relative in ("src/styles", "styles", "src/app", "app"):
        candidate = project / relative
        if candidate.is_dir():
            return candidate
    return project / "styles"


def install_plan(project: Path, css_dir: str | None) -> dict:
    root = project.resolve()
    if not root.is_dir():
        raise ValueError(f"project does not exist: {root}")
    destination = choose_css_dir(root, css_dir)
    destination = destination.resolve()
    if destination != root and root not in destination.parents:
        raise ValueError("CSS destination escapes the project root")
    files = [
        (UPSTREAM_CSS, destination / "typeset.css"),
        (PRESETS_CSS, destination / "typeset-presets.css"),
        (None, destination / "typeset-provenance.json"),
    ]
    if any(target.is_symlink() for _, target in files):
        raise ValueError("refusing a linked output file")
    return {
        "project": str(root),
        "destination": str(destination),
        "files": [
            {
                "source": str(source) if source else "generated from approved registry",
                "destination": str(target),
                "status": "collision" if target.exists() else "add",
            }
            for source, target in files
        ],
    }


def cmd_plan_install(args: argparse.Namespace) -> int:
    plan = install_plan(Path(args.project), args.css_dir)
    selected = next(
        (p for p in load_json(CATALOG_PATH)["presets"] if p["name"] == args.preset),
        None,
    )
    if not selected or selected["status"] != "approved":
        raise ValueError(f"preset is not approved: {args.preset}")
    plan["preset"] = selected
    print(json.dumps(plan, indent=2))
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    plan = install_plan(Path(args.project), args.css_dir)
    selected = next(
        (p for p in load_json(CATALOG_PATH)["presets"] if p["name"] == args.preset),
        None,
    )
    if not selected or selected["status"] != "approved":
        raise ValueError(f"preset is not approved: {args.preset}")
    collisions = [item for item in plan["files"] if item["status"] == "collision"]
    if not args.apply:
        plan["preset"] = selected
        plan["apply_required"] = True
        print(json.dumps(plan, indent=2))
        return 0
    if collisions and not args.overwrite:
        raise ValueError("existing destination files require --overwrite")
    project_css = project_typeset_css()
    Path(plan["destination"]).mkdir(parents=True, exist_ok=True)
    (Path(plan["destination"]) / "typeset.css").write_bytes(project_css)
    shutil.copy2(PRESETS_CSS, Path(plan["destination"]) / "typeset-presets.css")
    project_provenance = load_json(PROVENANCE_PATH)
    project_provenance["selected_preset"] = selected["name"]
    (Path(plan["destination"]) / "typeset-provenance.json").write_text(
        json.dumps(project_provenance, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"applied": True, "preset": selected, **plan}, indent=2))
    return 0


def preset_css(name: str, size: str, leading: str, flow: str) -> str:
    return (
        f"\n.typeset-{name} {{\n"
        f"  --typeset-size: {size};\n"
        f"  --typeset-leading: {leading};\n"
        f"  --typeset-flow: {flow};\n"
        "}\n"
    )


def cmd_create_preset(args: argparse.Namespace) -> int:
    if not NAME_RE.fullmatch(args.name):
        raise ValueError("name must be lowercase hyphen-case")
    for value in (args.size, args.leading, args.flow):
        if not VALUE_RE.fullmatch(value):
            raise ValueError(f"invalid CSS value: {value}")
    catalog = load_json(CATALOG_PATH)
    if any(p["name"] == args.name for p in catalog["presets"]):
        raise ValueError(f"preset already exists: {args.name}")
    entry = {
        "name": args.name,
        "status": "candidate",
        "surface": args.surface,
        "size": args.size,
        "leading": args.leading,
        "flow": args.flow,
    }
    result = {"catalog_entry": entry, "css": preset_css(args.name, args.size, args.leading, args.flow)}
    if not args.apply:
        result["apply_required"] = True
        print(json.dumps(result, indent=2))
        return 0
    catalog["presets"].append(entry)
    CATALOG_PATH.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    with PRESETS_CSS.open("a", encoding="utf-8") as handle:
        handle.write(result["css"])
    print(json.dumps({"applied": True, **result}, indent=2))
    return 0


def upstream_request(path: str) -> urllib.request.Request:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "typeset-system-check"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    query = urllib.parse.urlencode({"path": path, "per_page": 1})
    return urllib.request.Request(
        f"https://api.github.com/repos/shadcn-ui/ui/commits?{query}",
        headers=headers,
    )


def latest_commit(path: str) -> str:
    with urllib.request.urlopen(upstream_request(path), timeout=20) as response:
        commits = json.load(response)
    if not commits:
        raise ValueError(f"no upstream commit found for {path}")
    return commits[0]["sha"]


def upstream_status(upstream: dict, latest=latest_commit) -> dict:
    pinned_by_path = {
        upstream["css_path"]: upstream["css_commit"],
        upstream["docs_path"]: upstream["docs_commit"],
    }
    current_by_path = {path: latest(path) for path in pinned_by_path}
    changed = [path for path, pinned in pinned_by_path.items() if current_by_path[path] != pinned]
    return {
        "pinned_by_path": pinned_by_path,
        "current_by_path": current_by_path,
        "changed_paths": changed,
        "update_available": bool(changed),
    }


def cmd_check_upstream(args: argparse.Namespace) -> int:
    status = upstream_status(load_json(PROVENANCE_PATH)["upstream"])
    print(json.dumps(status, indent=2))
    return 1 if status["update_available"] and args.fail_on_update else 0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_check_project(args: argparse.Namespace) -> int:
    project = Path(args.project).resolve()
    destination = choose_css_dir(project, args.css_dir)
    expected = load_json(PROVENANCE_PATH)
    project_provenance_path = destination / "typeset-provenance.json"
    errors: list[str] = []
    if not project_provenance_path.is_file():
        errors.append("missing typeset-provenance.json")
        project_provenance = {}
    else:
        project_provenance = load_json(project_provenance_path)
    if project_provenance.get("registry_version") != expected["registry_version"]:
        errors.append("project registry version is stale")
    preset = project_provenance.get("selected_preset")
    approved = {p["name"] for p in load_json(CATALOG_PATH)["presets"] if p["status"] == "approved"}
    if preset not in approved:
        errors.append("selected preset is missing or not approved")
    for name, contents in (("typeset.css", project_typeset_css()), ("typeset-presets.css", PRESETS_CSS.read_bytes())):
        target = destination / name
        if not target.is_file():
            errors.append(f"missing {name}")
        elif target.read_bytes() != contents:
            errors.append(f"local override or drift detected in {name}")
    print(json.dumps({"current": not errors, "project": str(project), "preset": preset, "errors": errors}, indent=2))
    return 1 if errors else 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    sub.add_parser("list-presets").set_defaults(func=cmd_list)

    for name, func in (("plan-install", cmd_plan_install), ("install", cmd_install)):
        command = sub.add_parser(name)
        command.add_argument("--project", required=True)
        command.add_argument("--preset", required=True)
        command.add_argument("--css-dir")
        if name == "install":
            command.add_argument("--apply", action="store_true")
            command.add_argument("--overwrite", action="store_true")
        command.set_defaults(func=func)

    create = sub.add_parser("create-preset")
    create.add_argument("--name", required=True)
    create.add_argument("--surface", required=True)
    create.add_argument("--size", required=True)
    create.add_argument("--leading", required=True)
    create.add_argument("--flow", required=True)
    create.add_argument("--apply", action="store_true")
    create.set_defaults(func=cmd_create_preset)
    upstream = sub.add_parser("check-upstream")
    upstream.add_argument("--fail-on-update", action="store_true")
    upstream.set_defaults(func=cmd_check_upstream)
    check = sub.add_parser("check-project")
    check.add_argument("--project", required=True)
    check.add_argument("--css-dir")
    check.set_defaults(func=cmd_check_project)
    return root


def main() -> int:
    try:
        args = parser().parse_args()
        return args.func(args)
    except (ValueError, OSError, json.JSONDecodeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
