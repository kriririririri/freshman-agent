from handoff import add_to_queue
from journal import log_event, new_case_id
from knowledge import normalize, replace_slang
from local_model import find_similar_question, is_university_question, log_model_failure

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


def match_with_model(message, knowledge):
    questions = [key for key in knowledge]
    try:
        return find_similar_question(message, questions)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def transfer(category, reason, case_id=None):
    try:
        ticket_id = add_to_queue(category, reason)
    except OSError:
        return "Не удалось записать обращение. Обратись в учебный офис."

    if case_id:
        log_event(case_id, "handed_to_staff", category, "queue_add")

    return f"Обращение добавлено в очередь сотрудника. Номер: {ticket_id}."


def reply(message, knowledge):
    if not message.strip():
        return "Напишите вопрос."

    if len(message) > MAX_MESSAGE_LENGTH:
        return "Сократите сообщение до 1000 символов."

    message = replace_slang(message)
    case_id = new_case_id()
    log_event(case_id, "received")
    category = classify(message, knowledge)
    if category == "непонятно или вне темы":
        similar = match_with_model(message, knowledge)
        if similar:
            message, category = similar, "вопрос по базе"
    log_event(case_id, "classified", category)
    answer = build_answer(message, knowledge, category, case_id)
    log_event(case_id, "replied", category)
    return answer


def build_answer(message, knowledge, category, case_id):
    if category == "вопрос по базе":
        return knowledge[normalize(message)]

    if category == "заявка":
        return transfer(category, "Студент просит оформить заявку.", case_id)

    if category == "жалоба":
        return transfer(category, "Студент хочет подать жалобу.", case_id)

    text = normalize(message)
    if any(marker in text for marker in UNIVERSITY_MARKERS):
        return transfer(category, "Вопрос об университете без ответа в базе.", case_id)

    model_topic_markers = (
        "студенческ", "университет", "кампус", "библиотек",
        "стипенди", "зачёт", "зачет", "сесси", "куратор",
    )
    if not any(marker in text for marker in model_topic_markers):
        return "У меня пока нет ответа на этот вопрос."

    try:
        about_university = is_university_question(message)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        log_event(case_id, "model_unavailable", category, "fallback_reply")
        try:
            log_model_failure()
        except OSError:
            print("Не удалось записать событие сбоя модели.")

        return "Сейчас не могу уточнить вопрос. Попробуй позже или обратись в учебный офис."

    if about_university:
        return transfer(category, "Вопрос об университете без ответа в базе.", case_id)

    return "У меня пока нет ответа на этот вопрос."
