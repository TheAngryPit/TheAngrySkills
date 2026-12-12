"""Plan independently checked revisions. A missing ref fails its own job."""
import concurrent.futures
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sources = json.loads(Path("config/mirror-sources.json").read_text())["sources"]
sources.append(dict(id="hyperframes", repository="https://github.com/heygen-com/hyperframes.git",
                    branch="main", destination_root="skills/mirrors-hyperframes"))
by_id = {s["id"]: s for s in sources}
if len(by_id) != len(sources) or any(not re.fullmatch("[a-z0-9-]+", k) for k in by_id):
    raise SystemExit("Duplicate or invalid family")

def resolve(s):
    try:
        out = subprocess.check_output(["git", "ls-remote", "--exit-code", s["repository"],
                                       "refs/heads/" + s["branch"]], text=True, timeout=90)
        return out.split()[0]
    except (subprocess.SubprocessError, IndexError):
        return ""

if sys.argv[1] == "plan":
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        print("units=" + json.dumps(dict(zip(by_id, pool.map(resolve, sources)))))
    print("matrix=" + json.dumps(list(by_id)))
else:
    expected = json.loads(os.environ["PLAN"])
    if set(expected) != set(by_id):
        raise SystemExit("Incomplete family plan")
    for key in [os.environ["UNIT"]] if "UNIT" in os.environ else by_id:
        root = Path(by_id[key]["destination_root"])
        skills = list(root.glob("*/SKILL.md"))
        if not skills or not re.fullmatch("[a-f0-9]{40}", expected[key]):
            raise SystemExit("Missing family or upstream revision: " + key)
        for skill in skills:
            lines = skill.with_name("MIRROR.md").read_text().splitlines()
            if [x for x in lines if x.startswith("Commit: ")] != ["Commit: " + expected[key]]:
                raise SystemExit("Revision drift: " + str(skill))
