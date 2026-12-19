"""Aggregate existing outbound logs without writing records or exposing prospect IDs."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

CHANNELS = {"email": "email", "x-dms": "user_id", "linkedin": "linkedin_url"}
CLASSES = ("positive", "objection", "neutral", "ooo", "negative")


def instant(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("use a timestamp with a timezone")
    return dt


def field(record, key):
    value = record[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing {key}")
    return value.strip()


def person(row, channel):
    prospect = row.get("prospect", {})
    if channel == "email" and "prospect_email" in row:
        return field(row, "prospect_email").casefold()
    return field(prospect, CHANNELS[channel]).rstrip("/").casefold()


def summarize(sends, replies):
    counts = Counter(label for label, _ in replies.values())
    n = len(sends)
    positive = counts["positive"]
    eligible = n - counts["ooo"]
    touches = Counter(touch for label, touch in replies.values() if label == "positive")
    return dict(enrolled=n, total_sent=sum(sends.values()), any_reply=len(replies),
                **{label: counts[label] for label in CLASSES},
                reply_rate=len(replies) / n, positive_rate=positive / n,
                pos_plus_obj_rate=(positive + counts["objection"]) / n,
                ooo_filtered_denominator=eligible,
                ooo_filtered_rate=positive / eligible if eligible else None,
                positive_by_touch=dict(touches))


def cohorts(folder, start, end):
    if not folder.is_dir() or start >= end:
        raise ValueError("expected an outreach-log directory and an increasing window")
    sent = defaultdict(Counter)
    earliest = {}
    first = defaultdict(dict)
    seen = {}
    skipped = Counter()
    for name in (*CHANNELS, "email-replies", "manual-replies"):
        path = folder / (name + ".jsonl")
        if not path.exists():
            skipped["missing_" + name] += 1
            continue
        with path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    row = json.loads(line)
                    when = instant(field(row, "timestamp"))
                    if when >= end:
                        continue
                    if name in CHANNELS:
                        if when < start:
                            continue
                        action = row.get("founder_action")
                        status = row.get("send_status")
                        if action == "draft_only" or (status not in ("sent", "delivered") and
                                not (name == "email" and status is None and action in ("send", "edit_send"))):
                            skipped["unconfirmed_send"] += 1
                            continue
                        group = (name, field(row, "campaign"))
                        who = person(row, name)
                        key = (group, who)
                        msg = row.get("gmail_message_id") or row.get("send_response_id")
                        if msg:
                            identity = (name, msg)
                            if identity in seen:
                                if seen[identity] != key:
                                    raise ValueError("conflicting message identity")
                                continue
                            seen[identity] = key
                        earliest[key] = min(when, earliest.get(key, when))
                        sent[group][who] += 1
                        continue
                    if type(row.get("is_first_reply", True)) is not bool:
                        raise ValueError("invalid first-reply flag")
                    if row.get("is_first_reply") is False or row.get("classification") == "no_reply":
                        continue
                    channel = "email" if name == "email-replies" else field(row, "channel")
                    group = (channel, field(row, "campaign"))
                    who = person(row, channel)
                    if who not in sent.get(group, {}):
                        if when >= start:
                            skipped["outside_cohort"] += 1
                        continue
                    label = field(row, "classification").casefold()
                    if label not in CLASSES:
                        raise ValueError("unrecognized reply")
                    touch = row.get("touch_at_reply")
                    if touch is not None and (type(touch) is not int or touch < 1):
                        raise ValueError("invalid touch number")
                    candidate = (when, label, str(touch or "unknown"))
                    previous = first[group].get(who)
                    if previous and when == previous[0] and previous != candidate:
                        raise ValueError("conflicting first replies")
                    if not previous or when < previous[0]:
                        first[group][who] = candidate
                except (KeyError, ValueError, TypeError, AttributeError) as exc:
                    raise ValueError(f"{path.name} line {number}: invalid event or ambiguous attribution") from exc
    groups = []
    for group, people in sorted(sent.items()):
        replies = {}
        for who, (when, label, touch) in first[group].items():
            if when < earliest[group, who]:
                skipped["prior_reply"] += 1
                continue
            replies[who] = label, touch
        groups.append(dict(channel=group[0], campaign=group[1], **summarize(people, replies)))
    if not groups:
        raise ValueError("no confirmed sends in the window")
    return {"cohorts": groups, "coverage": dict(skipped)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--start", required=True, type=instant)
    parser.add_argument("--end", required=True, type=instant)
    args = parser.parse_args()
    try:
        print(json.dumps(cohorts(args.folder, args.start, args.end), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
