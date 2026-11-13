# AGENTS.md

Сервис «чат с моделью и вложениями» на FastAPI + Pydantic v2. Сообщение с файлами → промпт из истории и вложений → LLM-клиент → ответ в истории чата. LLM в репозитории - заглушка `FakeLLM` без сети, чаты хранятся в памяти.

## Команды

- `uv sync` - поставить зависимости
- `uv run pytest` - тесты
- `uv run ruff check` - линтер
- `uv run ruff format` - форматирование
- `uv run uvicorn app.main:app --reload` - локальный сервер

## Структура

- `app/main.py` - эндпоинты; LLM-клиент и хранилище - зависимости FastAPI (`get_llm`, `get_store`)
- `app/prompt.py` - сборка промпта: `build_prompt(history, attachments)`
- `app/extract.py` - текст из вложения для промпта (`text/*` и PDF через `pypdf`)
- `app/models.py` - `Chat`, `Message`, `Attachment`; `app/schemas.py` - схемы ответов API
- `app/llm.py` - протокол `LLMClient` и заглушка `FakeLLM` (`last_prompt` - последний промпт)
- `app/store.py` - хранилище чатов в памяти
- `tests/` - pytest; в тестах LLM подменяется на `FakeLLM`. `fixtures/` - файлы для тестов

## Правила

- Сначала план, потом код: опиши, что и в каких файлах меняешь, и дождись согласия.
- Новое поведение - сначала тест, который без правки падает.
- Зависимости только через `uv add` (dev - `uv add --dev`).
- Сгенерированные и lock-файлы (`uv.lock`) руками не править.
- Перед сдачей: `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` - зелёные.
