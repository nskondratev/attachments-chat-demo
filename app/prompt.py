from app.extract import UnreadableAttachmentError, extract_text
from app.models import Attachment, Message, Role

SYSTEM_PROMPT = (
    "Ты - ассистент, который помогает разбираться в материалах пользователя. "
    "Отвечай по-русски и опирайся на приложенные файлы."
)

ROLE_LABELS: dict[Role, str] = {"user": "Пользователь", "assistant": "Ассистент"}

MAX_ATTACHMENT_CHARS = 20_000


def build_prompt(history: list[Message], attachments: list[Attachment]) -> str:
    parts = [f"Система: {SYSTEM_PROMPT}"]
    parts.extend(f"{ROLE_LABELS[message.role]}: {message.text}" for message in history)
    if attachments:
        parts.append("Вложения:\n\n" + "\n\n".join(_render_attachment(a) for a in attachments))
    return "\n\n".join(parts)


def _render_attachment(attachment: Attachment) -> str:
    header = f"[Вложение: {attachment.filename}]"
    try:
        text = extract_text(attachment)
    except UnreadableAttachmentError as exc:
        return f"{header}\n({exc})"
    if text is None:
        return f"{header}\n(содержимое не поддерживается: {attachment.content_type})"
    return f"{header}\n{_truncate(text)}"


def _truncate(text: str) -> str:
    if len(text) <= MAX_ATTACHMENT_CHARS:
        return text
    note = f"[…обрезано: показано {MAX_ATTACHMENT_CHARS} из {len(text)} символов]"
    return f"{text[:MAX_ATTACHMENT_CHARS]}\n{note}"
