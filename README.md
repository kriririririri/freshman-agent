# Бот-помощник первокурсника

Каркас учебного проекта. Бот читает сообщения в терминале и ищет
совпадение в базе вопросов и ответов.

## Запуск в VS Code

1. Установите Python 3 и распакуйте архив.
2. В VS Code выберите **File → Open Folder** и откройте папку `freshman-agent`.
3. Выберите **Terminal → New Terminal** и выполните `python3 main.py`.
   На Windows можно использовать `py main.py`.
4. Для выхода введите `/exit`.

## Запуск с нуля

1. Установите Python 3.
2. Установите Ollama (https://ollama.com) и выполните `ollama pull qwen2.5:0.5b`. Ollama должна работать на `127.0.0.1:11434`. Без неё бот работает, но на сложных вопросах показывает запасной ответ.
3. Откройте папку `freshman-agent` в VS Code, в терминале выполните `python3 main.py`.
4. Команды в диалоге: `/report` (отчёт), `/exit` (выход).

## Бот в Telegram

Тот же агент (`reply`, журнал, `/report`) работает в Telegram через `telegram_bot.py`.

1. В Telegram откройте @BotFather, выполните `/newbot` и получите токен.
2. Создайте в папке проекта файл `.env` со строкой `TELEGRAM_BOT_TOKEN=ваш_токен` (файл в `.gitignore`, в репозиторий не попадает).
3. Запустите `python3 telegram_bot.py` и напишите боту. Остановка: Ctrl+C.

Бот работает, пока запущена программа на компьютере. Внешних библиотек не нужно.

## Журнал и проверка

- `python3 verify.py` проверяет хэш-цепочку `events.jsonl`. Для другого файла: `python3 verify.py путь/к/файлу`.
- `python3 analyze.py` выгружает `events.csv` и показывает самый долгий переход между этапами.

## Файлы

- `main.py` — диалог в терминале и команды.
- `telegram_bot.py` — тот же агент в Telegram.
- `agent.py` — классификация и выбор ответа.
- `journal.py` — журнал событий с хэш-цепочкой.
- `verify.py` — проверка журнала.
- `report.py` — отчёт для `/report`.
- `analyze.py` — выгрузка CSV и анализ времени.
- `local_model.py` — обращение к Ollama.
- `handoff.py` — очередь сотрудника.
- `knowledge.py`, `knowledge.json` — база знаний.
- `PROHIBITIONS.md`, `TEST_PLAN.md`, `PROMPT_LOG.md`, `REPORT.md` — материалы для сдачи.
