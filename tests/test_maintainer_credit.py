import runpy
import json
from pathlib import Path
from unittest.mock import patch

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/engineering/theangry-maintainer/scripts/check_authors.py"
check = runpy.run_path(str(SCRIPT))["main"]
SHA = "a" * 40


@pytest.mark.parametrize("accounts, more, status, message", [
    (["Ana", "Bob"], False, 0, "Linked: ana, bob"),
    (["Bob", "Ana"], False, 1, "Expected primary: ana"),
    (["Ana", "ANA", "Bob"], False, 1, "Repeated: ana"),
    (["Ana", "Eve"], False, 1, "Missing: bob"),
    (["Ana", "Bob", "Eve"], False, 1, "Unexpected: eve"),
    (["Ana", None], False, 1, "Unlinked: 1"),
    (["Ana", "Bob"], True, 2, "Unverified"),
])
def test_github_credit(accounts, more, status, message, capsys):
    nodes = [{"user": {"login": name} if name else None} for name in accounts]
    commit = {"oid": SHA, "author": nodes[0], "authors": {"nodes": nodes, "pageInfo": {"hasNextPage": more}}}
    with patch("sys.argv", [str(SCRIPT), "owner/repo", SHA, "@ana", "bob"]), patch("subprocess.run") as gh:
        gh.return_value.stdout = json.dumps({"data": {"repository": {"object": commit}}})
        assert check() == status
    out, err = capsys.readouterr()
    assert message in out + err
