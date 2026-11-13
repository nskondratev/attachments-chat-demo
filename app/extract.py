from io import BytesIO

from pypdf import PdfReader

from app.models import Attachment

TEXT_MEDIA_TYPES = {"application/json", "application/xml", "application/x-yaml"}


def extract_text(attachment: Attachment) -> str | None:
    """Текст вложения для промпта или None, если тип не поддерживается."""
    media_type = attachment.content_type.split(";")[0].strip().lower()
    if media_type.startswith("text/") or media_type in TEXT_MEDIA_TYPES:
        return attachment.data.decode("utf-8", errors="replace")
    if media_type == "application/pdf":
        reader = PdfReader(BytesIO(attachment.data))
        return "\n".join(page.extract_text() for page in reader.pages)
    return None
