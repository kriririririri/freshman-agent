import json


def normalize(text):
    return " ".join(text.casefold().split()).rstrip("?!.")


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
