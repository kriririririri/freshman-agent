from pathlib import Path

from agent import reply
from knowledge import load_knowledge

BASE_PATH = Path(__file__).with_name("knowledge.json")


def main():
    try:
        knowledge = load_knowledge(BASE_PATH)
    except ValueError as error:
        print(f"Ошибка базы знаний: {error}")
        return

    print("Помощник первокурсника. Для выхода введите /exit.")
    while True:
        try:
            message = input("Вы: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message.strip().lower() == "/exit":
            break
        print(f"Бот: {reply(message, knowledge)}")


if __name__ == "__main__":
    main()
