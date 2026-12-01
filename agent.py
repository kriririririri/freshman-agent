from handoff import add_to_queue
from knowledge import normalize
from local_model import is_university_question, log_model_failure

MAX_MESSAGE_LENGTH = 1000
UNIVERSITY_MARKERS = (
    "аудитори",
    "расписани",
    "деканат",
    "экзамен",
    "общежити",
    "столов",
)


def classify(message, knowledge):
    text = normalize(message)

    if text in knowledge:
        return "вопрос по базе"

    if "подать жалобу" in text or "хочу пожаловаться" in text:
        return "жалоба"

    if "подать заявку" in text or "нужна справка" in text:
        return "заявка"

    return "непонятно или вне темы"


def transfer(category, reason):
    try:
        ticket_id = add_to_queue(category, reason)
    except OSError:
        return "Не удалось записать обращение. Обратись в учебный офис."

    return f"Обращение добавлено в очередь сотрудника. Номер: {ticket_id}."


def reply(message, knowledge):
    if not message.strip():
        return "Напишите вопрос."

    if len(message) > MAX_MESSAGE_LENGTH:
        return "Сократите сообщение до 1000 символов."

    category = classify(message, knowledge)

    if category == "вопрос по базе":
        return knowledge[normalize(message)]

    if category == "заявка":
        return transfer(category, "Студент просит оформить заявку.")

    if category == "жалоба":
        return transfer(category, "Студент хочет подать жалобу.")

    text = normalize(message)
    if any(marker in text for marker in UNIVERSITY_MARKERS):
        return transfer(category, "Вопрос об университете без ответа в базе.")

    try:
        about_university = is_university_question(message)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        try:
            log_model_failure()
        except OSError:
            print("Не удалось записать событие сбоя модели.")

        return "Сейчас не могу уточнить вопрос. Попробуй позже или обратись в учебный офис."

    if about_university:
        return transfer(category, "Вопрос об университете без ответа в базе.")

    return "У меня пока нет ответа на этот вопрос."