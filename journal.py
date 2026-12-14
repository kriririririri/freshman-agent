import hashlib
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

JOURNAL_PATH = Path(__file__).with_name("events.jsonl")
GENESIS_HASH = "0" * 64


def new_case_id():
    return uuid4().hex


def compute_hash(event, prev_hash):
    body = {key: value for key, value in event.items() if key not in ("hash", "prev_hash")}
    data = prev_hash + json.dumps(body, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def read_events(path=JOURNAL_PATH):
    events = []
    try:
        with path.open(encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    events.append(json.loads(line))
    except FileNotFoundError:
        return []
    return events


def log_event(case_id, activity, category=None, action=None):
    event = {
        "case_id": case_id,
        "activity": activity,
        "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "category": category,
        "action": action,
    }

    try:
        events = read_events()
        prev_hash = events[-1]["hash"] if events else GENESIS_HASH
        event["prev_hash"] = prev_hash
        event["hash"] = compute_hash(event, prev_hash)
        with JOURNAL_PATH.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")
    except (OSError, ValueError, KeyError):
        print("Не удалось записать событие в журнал.")
