import json
import shutil
import subprocess
import sys
from pathlib import Path

from journal import JOURNAL_PATH

COPY_PATH = Path(__file__).with_name("events_tampered.jsonl")


def run_verify(path):
    result = subprocess.run(
        [sys.executable, "verify.py", str(path)],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent,
    )
    print(result.stdout.strip())


def main():
    if not JOURNAL_PATH.exists():
        print("Сначала запустите бота и задайте вопрос: журнала ещё нет.")
        return

    print("1. Проверка исходного журнала:")
    run_verify(JOURNAL_PATH)

    shutil.copy(JOURNAL_PATH, COPY_PATH)
    lines = COPY_PATH.read_text(encoding="utf-8").splitlines()
    if len(lines) < 2:
        print("В журнале меньше двух записей.")
        return

    event = json.loads(lines[1])
    event["activity"] = "replied"
    lines[1] = json.dumps(event, ensure_ascii=False)
    COPY_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("2. Во второй записи копии изменено поле activity. Проверка копии:")
    run_verify(COPY_PATH)
    COPY_PATH.unlink()


if __name__ == "__main__":
    main()
