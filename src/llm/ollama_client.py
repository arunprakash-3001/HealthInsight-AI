from __future__ import annotations

from dataclasses import dataclass

from src.utils.config import settings


@dataclass
class LLMResponse:
    content: str
    model: str
    available: bool = True


class OllamaClient:
    def __init__(self, model: str | None = None) -> None:
        self.model = model or settings.ollama_model

    def generate(self, prompt: str, system: str = "") -> LLMResponse:
        try:
            from langchain_ollama import OllamaLLM

            llm = OllamaLLM(model=self.model)
            full_prompt = f"{system.strip()}\n\n{prompt.strip()}".strip()
            return LLMResponse(content=llm.invoke(full_prompt), model=self.model)
        except Exception as exc:
            return LLMResponse(
                content=f"Local AI model is unavailable. Start Ollama and pull `{self.model}`. Technical detail: {exc}",
                model=self.model,
                available=False,
            )

