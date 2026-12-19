"""Build or compare the OpenClaw payload against the reviewed authoring checkout."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path, help="TheAngrySkills authoring checkout")
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
target = Path(__file__).resolve().parents[1] / "clawhub/skills"
payload = {
    "core/aegis-html-ledger": ("aegis-html-ledger", ["scripts/ledger.py", "scripts/ledger.html",
                                              "scripts/isa.py", "references/isa.md"]),
    "engineering/continuity-handoff": ("continuity-handoff", ["scripts/write-continuity-packet.mjs"]),
}
for source, (slug, paths) in payload.items():
    for path in paths:
        data = (args.source / "skills" / source / path).read_bytes()
        dest = target / slug / path
        if not dest.resolve().is_relative_to(target / slug) or dest.is_symlink():
            raise SystemExit(f"Unsafe destination: {dest}")
        if dest.exists() and dest.read_bytes() == data:
            continue
        if args.check:
            raise SystemExit(f"Out of date: {slug}/{path}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
