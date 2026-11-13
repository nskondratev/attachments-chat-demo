from datetime import datetime
from typing import Self

from pydantic import BaseModel

from app.models import Attachment, Chat, Message, Role


class AttachmentOut(BaseModel):
    filename: str
    content_type: str
    size: int

    @classmethod
    def from_attachment(cls, attachment: Attachment) -> Self:
        return cls(
            filename=attachment.filename,
            content_type=attachment.content_type,
            size=len(attachment.data),
        )


class MessageOut(BaseModel):
    role: Role
    text: str
    attachments: list[AttachmentOut]
    created_at: datetime

    @classmethod
    def from_message(cls, message: Message) -> Self:
        return cls(
            role=message.role,
            text=message.text,
            attachments=[AttachmentOut.from_attachment(a) for a in message.attachments],
            created_at=message.created_at,
        )


class ChatOut(BaseModel):
    id: str
    messages: list[MessageOut]

    @classmethod
    def from_chat(cls, chat: Chat) -> Self:
        return cls(id=chat.id, messages=[MessageOut.from_message(m) for m in chat.messages])
