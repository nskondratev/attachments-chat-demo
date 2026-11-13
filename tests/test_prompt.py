from app.models import Attachment, Message
from app.prompt import SYSTEM_PROMPT, build_prompt


def test_prompt_starts_with_system_instruction() -> None:
    prompt = build_prompt([], [])

    assert prompt.startswith(f"Система: {SYSTEM_PROMPT}")


def test_prompt_keeps_history_order() -> None:
    history = [
        Message(role="user", text="Что такое эмбеддинг?"),
        Message(role="assistant", text="Вектор, представляющий объект."),
        Message(role="user", text="А зачем он нужен?"),
    ]

    prompt = build_prompt(history, [])

    first = prompt.index("Пользователь: Что такое эмбеддинг?")
    second = prompt.index("Ассистент: Вектор, представляющий объект.")
    third = prompt.index("Пользователь: А зачем он нужен?")
    assert first < second < third


def test_prompt_without_attachments_has_no_attachments_block() -> None:
    prompt = build_prompt([Message(role="user", text="Привет")], [])

    assert "Вложения" not in prompt


def test_prompt_lists_attachment_names() -> None:
    attachments = [
        Attachment(filename="notes.txt", content_type="text/plain", data=b"..."),
        Attachment(filename="diagram.png", content_type="image/png", data=b"\x89PNG\r\n"),
    ]

    prompt = build_prompt([Message(role="user", text="Посмотри файлы")], attachments)

    assert "notes.txt" in prompt
    assert "diagram.png" in prompt
    assert prompt.index("notes.txt") < prompt.index("diagram.png")
