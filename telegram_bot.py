import json
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from agent import reply
from knowledge import load_knowledge
from report import build_report

BASE_PATH = Path(__file__).with_name("knowledge.json")
ENV_PATH = Path(__file__).with_name(".env")
API_URL = "https://api.telegram.org/bot{token}/{method}"
POLL_TIMEOUT = 30
SYSTEM_CA_FILE = "/etc/ssl/cert.pem"

START_TEXT = (
    "Привет! Я помощник первокурсника. Спроси, например: «Где находится столовая?». "
    "Команда /report показывает статистику обращений."
)


def load_token():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if token:
        return token
    try:
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "TELEGRAM_BOT_TOKEN":
                return value.strip().strip("\"'")
    except OSError:
        pass
    return ""


def make_ssl_context():
    if os.path.exists(SYSTEM_CA_FILE) and not os.environ.get("SSL_CERT_FILE"):
        return ssl.create_default_context(cafile=SYSTEM_CA_FILE)
    return ssl.create_default_context()


def call_api(token, method, params=None, timeout=POLL_TIMEOUT + 10):
    data = urllib.parse.urlencode(params or {}).encode("utf-8")
    url = API_URL.format(token=token, method=method)
    with urllib.request.urlopen(url, data=data, timeout=timeout, context=make_ssl_context()) as response:
        return json.loads(response.read().decode("utf-8"))


def answer_text(text, knowledge):
    command = text.strip().split("@")[0].lower()
    if command == "/start":
        return START_TEXT
    if command == "/report":
        return build_report()
    return reply(text, knowledge)


def handle_update(token, update, knowledge):
    message = update.get("message") or {}
    text = message.get("text")
    chat = message.get("chat") or {}
    if not text or "id" not in chat:
        return
    call_api(token, "sendMessage", {"chat_id": chat["id"], "text": answer_text(text, knowledge)})


def run(token, knowledge):
    offset = 0
    print("Telegram-бот запущен. Остановка: Ctrl+C.")
    while True:
        try:
            result = call_api(token, "getUpdates", {"timeout": POLL_TIMEOUT, "offset": offset})
            for update in result.get("result", []):
                offset = update["update_id"] + 1
                try:
                    handle_update(token, update, knowledge)
                except (urllib.error.URLError, OSError) as error:
                    print(f"Не удалось ответить: {error}")
        except urllib.error.HTTPError as error:
            if error.code in (401, 404):
                print("Telegram не принял токен. Проверьте TELEGRAM_BOT_TOKEN.")
                return
            print(f"Ошибка Telegram: {error}")
            time.sleep(5)
        except (urllib.error.URLError, OSError, ValueError) as error:
            print(f"Нет связи с Telegram: {error}")
            time.sleep(5)


def main():
    token = load_token()
    if not token:
        print("Не найден токен. Создайте файл .env со строкой TELEGRAM_BOT_TOKEN=ваш_токен.")
        return
    try:
        knowledge = load_knowledge(BASE_PATH)
    except ValueError as error:
        print(f"Ошибка базы знаний: {error}")
        return
    try:
        run(token, knowledge)
    except KeyboardInterrupt:
        print("\nБот остановлен.")


if __name__ == "__main__":
    main()
