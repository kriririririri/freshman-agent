import csv
from datetime import datetime
from pathlib import Path

from journal import read_events

CSV_PATH = Path(__file__).with_name("events.csv")
FIELDS = ["case_id", "activity", "timestamp", "category", "action"]


def export_csv(events, path=CSV_PATH):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for event in events:
            writer.writerow({name: event.get(name) for name in FIELDS})


def transition_times(events):
    cases = {}
    for event in events:
        if event["case_id"] is None:
            continue
        cases.setdefault(event["case_id"], []).append(event)

    durations = {}
    for steps in cases.values():
        steps.sort(key=lambda e: e["timestamp"])
        for first, second in zip(steps, steps[1:]):
            start = datetime.fromisoformat(first["timestamp"])
            end = datetime.fromisoformat(second["timestamp"])
            key = (first["activity"], second["activity"])
            durations.setdefault(key, []).append((end - start).total_seconds())

    return {key: sum(v) / len(v) for key, v in durations.items()}


def main():
    events = [e for e in read_events() if "case_id" in e]
    if not events:
        print("Журнал пуст.")
        return

    export_csv(events)
    print(f"Выгружено событий: {len(events)} -> {CSV_PATH.name}")

    averages = transition_times(events)
    if not averages:
        print("Нет обращений с двумя и более событиями.")
        return

    for (start, end), seconds in sorted(averages.items(), key=lambda x: -x[1]):
        print(f"{start} -> {end}: {seconds:.3f} с в среднем")

    (start, end), seconds = max(averages.items(), key=lambda x: x[1])
    print(f"Дольше всего: {start} -> {end} ({seconds:.3f} с)")


if __name__ == "__main__":
    main()
