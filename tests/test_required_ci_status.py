from pathlib import Path

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "skill-stack-ci.yml"


def test_trusted_dispatch_reports_the_required_check_on_the_exact_head():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "    name: Validate skill stack\n" in workflow
    loop = 'for context in "Skill stack CI (trusted main)" "Validate skill stack"; do'
    assert workflow.count(loop) == 2
    assert workflow.index(loop) < workflow.index("    name: Validate skill stack\n") < workflow.rindex(loop)
    assert workflow.count('statuses/${TARGET_SHA}" \\\n              -f state=') == 2
