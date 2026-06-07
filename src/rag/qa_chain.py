from __future__ import annotations

from dataclasses import dataclass, field

from src.llm.ollama_client import OllamaClient
from src.rag.vector_store import ReportVectorStore, SourceChunk
from src.utils.constants import DISCLAIMER


@dataclass
class ChatTurn:
    role: str
    content: str


@dataclass
class RAGAnswer:
    answer: str
    sources: list[SourceChunk] = field(default_factory=list)


class ReportQA:
    def __init__(self, store: ReportVectorStore | None = None, client: OllamaClient | None = None) -> None:
        self.store = store or ReportVectorStore()
        self.client = client or OllamaClient()

    def answer(self, question: str, report_id: str | None = None, history: list[ChatTurn] | None = None) -> RAGAnswer:
        sources = self.store.retrieve(question, report_id=report_id, k=4)
        if not sources:
            return RAGAnswer(
                answer=f"I could not find relevant context in the indexed report. {DISCLAIMER}",
                sources=[],
            )
        context = "\n\n".join(f"[source {idx}] {source.content}" for idx, source in enumerate(sources, start=1))
        history_text = "\n".join(f"{turn.role}: {turn.content}" for turn in (history or [])[-6:])
        response = self.client.generate(
            prompt=(
                "Answer the user's question using only the retrieved report context. "
                "If the context does not contain the answer, say that the report context does not provide it. "
                "Include source citations like [source 1]. Do not diagnose.\n\n"
                f"Conversation history:\n{history_text}\n\nContext:\n{context}\n\nQuestion: {question}"
            ),
            system="You are a careful healthcare report assistant. Use only retrieved context.",
        )
        if not response.available:
            return RAGAnswer(
                answer=response.content,
                sources=sources,
           )
        return RAGAnswer(answer=f"{response.content.strip()}\n\n{DISCLAIMER}", sources=sources)

