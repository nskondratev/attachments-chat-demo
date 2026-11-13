from pathlib import Path

from app.models import Attachment, Message
from app.prompt import SYSTEM_PROMPT, build_prompt

NOTES_PHRASE = "фиолетовый жираф играет на виолончели"
LECTURE_PHRASE = "енот ищет холодильник в темноте"
ATTACHMENT_CHAR_LIMIT = 20_000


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


def _attachment(path: Path, content_type: str) -> Attachment:
    return Attachment(filename=path.name, content_type=content_type, data=path.read_bytes())


def test_prompt_includes_text_attachment(fixtures_dir: Path) -> None:
    notes = _attachment(fixtures_dir / "notes.txt", "text/plain")

    prompt = build_prompt([Message(role="user", text="Что в заметках?")], [notes])

    assert NOTES_PHRASE in prompt


def test_prompt_includes_pdf_text(fixtures_dir: Path) -> None:
    lecture = _attachment(fixtures_dir / "lecture.pdf", "application/pdf")

    prompt = build_prompt([Message(role="user", text="О чём лекция?")], [lecture])

    assert LECTURE_PHRASE in prompt


def test_attachment_truncated_to_limit(fixtures_dir: Path) -> None:
    text = (fixtures_dir / "big.txt").read_text(encoding="utf-8")
    assert len(text) > ATTACHMENT_CHAR_LIMIT
    big = _attachment(fixtures_dir / "big.txt", "text/plain")

    prompt = build_prompt([Message(role="user", text="Почему скачет loss?")], [big])

    assert text[:ATTACHMENT_CHAR_LIMIT] in prompt
    assert text[ATTACHMENT_CHAR_LIMIT : ATTACHMENT_CHAR_LIMIT + 100] not in prompt
    assert "обрезано" in prompt
