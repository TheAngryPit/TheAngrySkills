import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/founder-gtm/gtm-get-better/scripts/cohorts.py"


def log(root, name, *rows):
    with (root / f"{name}.jsonl").open("w") as stream:
        for row in rows:
            print(json.dumps({"timestamp": "2026-03-02T00:00:00Z", "campaign": "a", **row}), file=stream)


def run(root):
    return subprocess.run([sys.executable, SCRIPT, root, "--start", "2026-03-01T00:00:00Z",
                           "--end", "2026-04-01T00:00:00Z"], capture_output=True, text=True)


def email(name, msg):
    return {"prospect": {"email": name}, "gmail_message_id": msg, "founder_action": "send"}


def test_unique_people_and_earliest_reply(tmp_path):
    log(tmp_path, "email", email("a@sample", "m"), email("a@sample", "m"), email("A@sample", "n"),
        email("b@sample", "b"), {**email("x@sample", "x"), "founder_action": "draft_only"},
        {**email("c@sample", "c"), "timestamp": "2026-04-01T00:00:00Z"})
    reply = {"prospect_email": "a@sample", "classification": "positive"}
    log(tmp_path, "email-replies", {**reply, "classification": "negative", "timestamp": "2026-03-04T00:00:00Z"},
        {**reply, "touch_at_reply": 2}, {**reply, "prospect_email": "b@sample", "is_first_reply": False})
    result = run(tmp_path)
    assert result.returncode == 0 and "@sample" not in result.stdout
    row, = json.loads(result.stdout)["cohorts"]
    assert (row["enrolled"], row["total_sent"], row["any_reply"]) == (2, 3, 1)
    assert row["positive_by_touch"] == {"2": 1}
    assert row["positive_rate"] == row["reply_rate"] == 0.5


def test_manual_cohorts_and_no_eligible_recipients(tmp_path):
    x = {"prospect": {"user_id": "42"}, "send_status": "sent"}
    log(tmp_path, "x-dms", x, {**x, "campaign": "b"})
    log(tmp_path, "linkedin", {"send_status": "queued"})
    log(tmp_path, "manual-replies", {**x, "classification": "OOO", "channel": "x-dms"})
    result = json.loads(run(tmp_path).stdout)
    a, b = result["cohorts"]
    assert a["ooo_filtered_rate"] is None and a["ooo_filtered_denominator"] == 0
    assert b["reply_rate"] == 0 and result["coverage"]["unconfirmed_send"] == 1


@pytest.mark.parametrize("event", [None, {"send_status": "sent"}, {"founder_action": "draft_only"}])
def test_bad_or_empty_cohort_stops_before_analysis(tmp_path, event):
    if event:
        log(tmp_path, "email", event)
    result = run(tmp_path)
    assert result.returncode != 0 and result.stdout == ""


@pytest.mark.parametrize("bad", [{"is_first_reply": "false"}, {"touch_at_reply": 0}])
def test_bad_reply_cannot_affect_rates(tmp_path, bad):
    log(tmp_path, "email", email("a@sample", "m"))
    log(tmp_path, "email-replies", {"prospect_email": "a@sample", "classification": "positive", **bad})
    result = run(tmp_path)
    assert result.returncode != 0 and not result.stdout
    assert "email-replies.jsonl line 1" in result.stderr and "@sample" not in result.stderr
