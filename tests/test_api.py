from pathlib import Path

from fastapi.testclient import TestClient

from app.llm import FakeLLM


def test_create_chat(client: TestClient) -> None:
    response = client.post("/chats")

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["messages"] == []


def test_get_unknown_chat_returns_404(client: TestClient) -> None:
    response = client.get("/chats/unknown")

    assert response.status_code == 404


def test_send_message_returns_assistant_reply(
    client: TestClient, chat_id: str, llm: FakeLLM
) -> None:
    response = client.post(f"/chats/{chat_id}/messages", data={"text": "Привет!"})

    assert response.status_code == 200
    reply = response.json()
    assert reply["role"] == "assistant"
    assert reply["text"].startswith("FakeLLM:")
    assert llm.last_prompt is not None
    assert "Пользователь: Привет!" in llm.last_prompt


def test_send_message_stores_both_messages(client: TestClient, chat_id: str) -> None:
    client.post(f"/chats/{chat_id}/messages", data={"text": "Привет!"})

    messages = client.get(f"/chats/{chat_id}").json()["messages"]

    assert [m["role"] for m in messages] == ["user", "assistant"]
    assert messages[0]["text"] == "Привет!"


def test_send_message_to_unknown_chat_returns_404(client: TestClient) -> None:
    response = client.post("/chats/unknown/messages", data={"text": "Привет!"})

    assert response.status_code == 404


def test_send_message_requires_text(client: TestClient, chat_id: str) -> None:
    response = client.post(f"/chats/{chat_id}/messages", data={"text": ""})

    assert response.status_code == 422


def test_send_message_with_attachments_stores_metadata(
    client: TestClient, chat_id: str, fixtures_dir: Path
) -> None:
    notes = (fixtures_dir / "notes.txt").read_bytes()
    lecture = (fixtures_dir / "lecture.pdf").read_bytes()
    files = [
        ("files", ("notes.txt", notes, "text/plain")),
        ("files", ("lecture.pdf", lecture, "application/pdf")),
    ]

    response = client.post(f"/chats/{chat_id}/messages", data={"text": "Что тут?"}, files=files)

    assert response.status_code == 200
    user_message = client.get(f"/chats/{chat_id}").json()["messages"][0]
    assert user_message["attachments"] == [
        {"filename": "notes.txt", "content_type": "text/plain", "size": len(notes)},
        {"filename": "lecture.pdf", "content_type": "application/pdf", "size": len(lecture)},
    ]


def test_send_message_accepts_large_file(
    client: TestClient, chat_id: str, fixtures_dir: Path
) -> None:
    big = (fixtures_dir / "big.txt").read_bytes()
    files = [("files", ("big.txt", big, "text/plain"))]

    response = client.post(f"/chats/{chat_id}/messages", data={"text": "Вот лог"}, files=files)

    assert response.status_code == 200
    user_message = client.get(f"/chats/{chat_id}").json()["messages"][0]
    assert user_message["attachments"][0]["size"] == len(big)


def test_send_message_rejects_too_many_files(client: TestClient, chat_id: str) -> None:
    files = [("files", (f"note{i}.txt", b"text", "text/plain")) for i in range(6)]

    response = client.post(f"/chats/{chat_id}/messages", data={"text": "Много"}, files=files)

    assert response.status_code == 422
    assert client.get(f"/chats/{chat_id}").json()["messages"] == []


def test_broken_pdf_does_not_break_request(client: TestClient, chat_id: str, llm: FakeLLM) -> None:
    files = [("files", ("broken.pdf", b"%PDF-1.7\nnot really a pdf", "application/pdf"))]

    response = client.post(f"/chats/{chat_id}/messages", data={"text": "Что тут?"}, files=files)

    assert response.status_code == 200
    assert llm.last_prompt is not None
    assert "[Вложение: broken.pdf]" in llm.last_prompt
    assert "не удалось прочитать PDF" in llm.last_prompt


def test_prompt_includes_previous_messages(client: TestClient, chat_id: str, llm: FakeLLM) -> None:
    client.post(f"/chats/{chat_id}/messages", data={"text": "Первый вопрос"})
    client.post(f"/chats/{chat_id}/messages", data={"text": "Второй вопрос"})

    assert llm.last_prompt is not None
    assert "Пользователь: Первый вопрос" in llm.last_prompt
    assert "Ассистент: FakeLLM:" in llm.last_prompt
    assert llm.last_prompt.rstrip().endswith("Пользователь: Второй вопрос")
