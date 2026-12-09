import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "scripts" / "mirror-license.mjs"
COMMIT = "5a37a6329fbad3666c3207392a6a7c0110e92efb"
SOURCE = {
    "id": "vercel-agent-skills",
    "repository": "https://github.com/vercel-labs/agent-skills.git",
    "license_notice": {"license": "MIT", "statement_file": "README.md", "statement": "## License\n\nMIT"},
}


def call(function, *arguments):
    program = (
        f"import * as m from {json.dumps(MODULE.as_uri())};"
        "const [name, args] = JSON.parse(process.argv[1]);"
        "console.log(JSON.stringify(m[name](...args)));"
    )
    result = subprocess.run(["node", "--input-type=module", "--eval", program, json.dumps([function, list(arguments)])],
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def test_notice_quotes_the_upstream_statement_at_the_pinned_commit(tmp_path):
    (tmp_path / "README.md").write_text("# Agent skills\n\n## License\n\nMIT\n")
    notice = call("licenseNotice", SOURCE, str(tmp_path), COMMIT)
    assert f"Commit: {COMMIT}\n" in notice
    assert "> ## License\n>\n> MIT\n" in notice
    assert f"https://github.com/vercel-labs/agent-skills/blob/{COMMIT}/README.md" in notice
    assert "Copyright" not in notice


def test_notice_stops_when_upstream_no_longer_states_the_license(tmp_path):
    (tmp_path / "README.md").write_text("# Agent skills\n\n## License\n\nSee LICENSE.\n")
    with pytest.raises(RuntimeError, match="license statement not found in README.md"):
        call("licenseNotice", SOURCE, str(tmp_path), COMMIT)


def test_check_flags_unlicensed_skills_and_stale_notices(tmp_path):
    bare = tmp_path / "bare"
    bare.mkdir()
    stale = tmp_path / "stale"
    stale.mkdir()
    (stale / "LICENSE-NOTICE.md").write_text(f"Commit: {'0' * 40}\nhttps://github.com/o/r/blob/{'0' * 40}/README.md\n")
    licensed = tmp_path / "licensed"
    licensed.mkdir()
    (licensed / "LICENSE").write_text("MIT License\n")
    assert call("licenseFailures", "v/bare", str(bare), COMMIT) == ["v/bare: no license file"]
    assert call("licenseFailures", "v/stale", str(stale), COMMIT) == [
        f"v/stale: license notice does not cite the mirrored commit {COMMIT}"]
    assert call("licenseFailures", "v/licensed", str(licensed), COMMIT) == []
