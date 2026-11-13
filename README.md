# Attachments Chat

Небольшой сервис «чат с моделью и вложениями» на FastAPI. Пользователь создаёт чат, отправляет сообщения с файлами, сервис собирает промпт из истории переписки и вложений и передаёт его LLM-клиенту. Ответ модели сохраняется в истории чата.

Вместо настоящей модели подключена заглушка `FakeLLM`: она работает без сети и отвечает детерминированно. Чаты хранятся в памяти процесса.

## Запуск

Нужен [uv](https://docs.astral.sh/uv/) - он сам поставит Python 3.12 и зависимости.

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Документация API - на http://127.0.0.1:8000/docs.

## Пример

```bash
# создать чат
curl -s -X POST http://127.0.0.1:8000/chats

# отправить сообщение с файлами (до 5 штук)
curl -s -X POST http://127.0.0.1:8000/chats/<chat_id>/messages \
  -F "text=Что в этих материалах?" \
  -F "files=@fixtures/notes.txt" \
  -F "files=@fixtures/lecture.pdf"

# посмотреть историю
curl -s http://127.0.0.1:8000/chats/<chat_id>
```

## Разработка

```bash
uv run pytest              # тесты
uv run ruff check          # линтер
uv run ruff format         # форматирование
```

Правила работы с кодом - в [AGENTS.md](AGENTS.md).
