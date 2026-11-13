from app.models import Attachment, Message, Role

SYSTEM_PROMPT = (
    "Ты - ассистент, который помогает разбираться в материалах пользователя. "
    "Отвечай по-русски и опирайся на приложенные файлы."
)

ROLE_LABELS: dict[Role, str] = {"user": "Пользователь", "assistant": "Ассистент"}


def build_prompt(history: list[Message], attachments: list[Attachment]) -> str:
    parts = [f"Система: {SYSTEM_PROMPT}"]
    parts.extend(f"{ROLE_LABELS[message.role]}: {message.text}" for message in history)
    if attachments:
        parts.append("Вложения:\n" + "\n".join(_render_attachment(a) for a in attachments))
    return "\n\n".join(parts)


def _render_attachment(attachment: Attachment) -> str:
    return f"[Вложение: {attachment.filename}]"
