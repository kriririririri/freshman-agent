from knowledge import normalize

MAX_MESSAGE_LENGTH = 1000

def classify(message, knowledge):
    text = normalize(message)

    if text in knowledge:
        return "вопрос по базе"

    if "подать жалобу" in text or "хочу пожаловаться" in text:
        return "жалоба"

    if "подать заявку" in text or "нужна справка" in text:
        return "заявка"

    return "непонятно или вне темы"

def reply(message, knowledge):
    if not message.strip():
        return "Напишите вопрос."
    if len(message) > MAX_MESSAGE_LENGTH:
        return "Сократите сообщение до 1000 символов."

    category = classify(message, knowledge)

    if category == "вопрос по базе":
        return knowledge[normalize(message)]
    if category == "заявка":
        return "По заявке обратись в учебный офис."
    if category == "жалоба":
        return "С жалобой обратись к куратору или в учебный офис."

    return "У меня пока нет ответа на этот вопрос."
