import json
import re


def normalize(text):
    return " ".join(text.casefold().split()).rstrip("?!.")


SLANG = {
    "общаг": "общежитие",
    "столовк": "столовая",
    "пожрат": "поесть",
    "похават": "поесть",
    "препод": "преподаватель",
    "физр": "физкультура",
}
SLANG_EXTRA_LETTERS = 3


def replace_slang(text):
    def fix(match):
        word = match.group()
        for stem, standard in SLANG.items():
            if word == stem:
                return standard
            if not stem.endswith("ь") and word.startswith(stem) and len(word) <= len(stem) + SLANG_EXTRA_LETTERS:
                return standard
        return word

    return re.sub(r"[а-яё]+", fix, text.casefold())


def load_knowledge(path):
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name}: {error}") from error

    if not isinstance(records, list):
        raise ValueError("ожидается список записей.")

    knowledge = {}
    for number, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"запись {number}: ожидается объект.")
        question = record.get("question")
        answer = record.get("answer")
        if not isinstance(question, str) or not normalize(question):
            raise ValueError(f"запись {number}: нужен непустой вопрос.")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(f"запись {number}: нужен непустой ответ.")
        key = normalize(question)
        if key in knowledge:
            raise ValueError(f"запись {number}: вопрос повторяется.")
        knowledge[key] = answer.strip()
    return knowledge
