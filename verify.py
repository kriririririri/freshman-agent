import json
import sys
from pathlib import Path

from journal import GENESIS_HASH, JOURNAL_PATH, compute_hash


def verify(path):
    prev_hash = GENESIS_HASH
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError:
                return number, "строка не читается как JSON"
            if event.get("prev_hash") != prev_hash:
                return number, "нарушена связь с предыдущей записью"
            if event.get("hash") != compute_hash(event, prev_hash):
                return number, "содержимое записи изменено"
            prev_hash = event["hash"]
    return None, None


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else JOURNAL_PATH
    try:
        number, problem = verify(path)
    except OSError as error:
        print(f"Не удалось открыть журнал: {error}")
        sys.exit(2)

    if number is None:
        print("Журнал цел.")
    else:
        print(f"Нарушение в строке {number}: {problem}.")
        sys.exit(1)


if __name__ == "__main__":
    main()
