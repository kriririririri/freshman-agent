from knowledge import normalize

MAX_MESSAGE_LENGTH = 1000


def reply(message, knowledge):
    if not message.strip():
        return "Напишите вопрос."
    if len(message) > MAX_MESSAGE_LENGTH:
        return "Сократите сообщение до 1000 символов."

    question = normalize(message)
    return knowledge.get(question, "У меня пока нет ответа на этот вопрос.")
