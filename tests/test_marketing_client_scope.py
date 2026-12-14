from pathlib import Path


def test_marketing_intake_limits_client_access_and_saved_data():
    plan = Path(__file__).resolve().parents[1] / "skills/mirrors-marketing/marketing-plan/SKILL.md"
    intake = plan.read_text().split("### Phase 1", 1)[1].split("### Phase 2", 1)[0]
    assert "authorized for this client and task" in intake
    assert "whatever tools are connected" not in intake
    assert "raw billing records" in intake
    method = (plan.parent / "references/methodology.md").read_text()
    assert "authorized for this client and task" in method
    assert "If MCPs/APIs are wired for this client, pull:" not in method
