import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

QUEUE_PATH = Path(__file__).with_name("staff_queue.jsonl")


def add_to_queue(category, reason):
    ticket = {
        "id": uuid4().hex,
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
        "category": category,
        "reason": reason,
    }

    with QUEUE_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(ticket, ensure_ascii=False) + "\n")

    return ticket["id"]