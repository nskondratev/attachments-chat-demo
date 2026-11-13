from typing import Protocol


class LLMClient(Protocol):
    def complete(self, prompt: str) -> str: ...


class FakeLLM:
    """Детерминированная заглушка модели: без сети, запоминает последний промпт."""

    def __init__(self) -> None:
        self.last_prompt: str | None = None

    def complete(self, prompt: str) -> str:
        self.last_prompt = prompt
        lines = prompt.count("\n") + 1
        return f"FakeLLM: получила промпт на {len(prompt)} символов ({lines} строк)."
