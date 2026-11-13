from app.models import Chat, Message


class ChatNotFoundError(Exception):
    def __init__(self, chat_id: str) -> None:
        super().__init__(f"Chat {chat_id} not found")
        self.chat_id = chat_id


class ChatStore:
    def __init__(self) -> None:
        self._chats: dict[str, Chat] = {}

    def create(self) -> Chat:
        chat = Chat()
        self._chats[chat.id] = chat
        return chat

    def get(self, chat_id: str) -> Chat:
        try:
            return self._chats[chat_id]
        except KeyError:
            raise ChatNotFoundError(chat_id) from None

    def add_message(self, chat_id: str, message: Message) -> None:
        self.get(chat_id).messages.append(message)
