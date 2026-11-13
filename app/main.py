from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import JSONResponse

from app.llm import FakeLLM, LLMClient
from app.models import Attachment, Message
from app.prompt import build_prompt
from app.schemas import ChatOut, MessageOut
from app.store import ChatNotFoundError, ChatStore

MAX_FILES_PER_MESSAGE = 5

app = FastAPI(title="Attachments Chat")

_store = ChatStore()
_llm = FakeLLM()


def get_store() -> ChatStore:
    return _store


def get_llm() -> LLMClient:
    return _llm


StoreDep = Annotated[ChatStore, Depends(get_store)]
LLMDep = Annotated[LLMClient, Depends(get_llm)]


@app.exception_handler(ChatNotFoundError)
async def chat_not_found(_: Request, exc: ChatNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": f"Чат {exc.chat_id} не найден"},
    )


@app.post("/chats", status_code=status.HTTP_201_CREATED)
def create_chat(store: StoreDep) -> ChatOut:
    return ChatOut.from_chat(store.create())


@app.get("/chats/{chat_id}")
def get_chat(chat_id: str, store: StoreDep) -> ChatOut:
    return ChatOut.from_chat(store.get(chat_id))


@app.post("/chats/{chat_id}/messages")
def send_message(
    chat_id: str,
    text: Annotated[str, Form(min_length=1)],
    store: StoreDep,
    llm: LLMDep,
    files: Annotated[list[UploadFile] | None, File()] = None,
) -> MessageOut:
    files = files or []
    if len(files) > MAX_FILES_PER_MESSAGE:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Можно приложить не больше {MAX_FILES_PER_MESSAGE} файлов",
        )

    chat = store.get(chat_id)
    attachments = [_to_attachment(upload) for upload in files]
    store.add_message(chat_id, Message(role="user", text=text, attachments=attachments))

    prompt = build_prompt(chat.messages, attachments)
    reply = Message(role="assistant", text=llm.complete(prompt))
    store.add_message(chat_id, reply)
    return MessageOut.from_message(reply)


def _to_attachment(upload: UploadFile) -> Attachment:
    return Attachment(
        filename=upload.filename or "без имени",
        content_type=upload.content_type or "application/octet-stream",
        data=upload.file.read(),
    )
