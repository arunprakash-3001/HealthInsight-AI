from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.rag.chunking import chunk_text
from src.utils.config import settings


@dataclass
class SourceChunk:
    content: str
    source: str
    index: int


class ReportVectorStore:
    def __init__(self, persist_directory: Path | None = None) -> None:
        self.persist_directory = settings.resolve(persist_directory or settings.chroma_dir)

    def index_report(self, report_id: str, text: str) -> int:
        chunks = chunk_text(text)
        if not chunks:
            return 0
        try:
            from langchain_chroma import Chroma
            from langchain_core.documents import Document
            from langchain_ollama import OllamaEmbeddings

            docs = [
                Document(page_content=chunk, metadata={"report_id": report_id, "source": f"{report_id}#chunk-{idx}"})
                for idx, chunk in enumerate(chunks, start=1)
            ]
            embeddings = OllamaEmbeddings(model=settings.ollama_embed_model)
            Chroma.from_documents(
                documents=docs,
                embedding=embeddings,
                persist_directory=str(self.persist_directory),
                collection_name="medical_reports",
            )
            return len(docs)
        except Exception:
            fallback_dir = self.persist_directory / "fallback"
            fallback_dir.mkdir(parents=True, exist_ok=True)
            for idx, chunk in enumerate(chunks, start=1):
                (fallback_dir / f"{report_id}_{idx}.txt").write_text(chunk, encoding="utf-8")
            return len(chunks)

    def retrieve(self, query: str, report_id: str | None = None, k: int = 4) -> list[SourceChunk]:
        try:
            from langchain_chroma import Chroma
            from langchain_ollama import OllamaEmbeddings

            embeddings = OllamaEmbeddings(model=settings.ollama_embed_model)
            store = Chroma(
                collection_name="medical_reports",
                embedding_function=embeddings,
                persist_directory=str(self.persist_directory),
            )
            where = {"report_id": report_id} if report_id else None
            docs = store.similarity_search(query, k=k, filter=where)
            return [
                SourceChunk(content=doc.page_content, source=doc.metadata.get("source", "report"), index=idx)
                for idx, doc in enumerate(docs, start=1)
            ]
        except Exception:
            return self._fallback_retrieve(query, report_id, k)

    def _fallback_retrieve(self, query: str, report_id: str | None, k: int) -> list[SourceChunk]:
        fallback_dir = self.persist_directory / "fallback"
        if not fallback_dir.exists():
            return []
        query_terms = {term.lower() for term in query.split() if len(term) > 2}
        scored: list[tuple[int, Path, str]] = []
        pattern = f"{report_id}_*.txt" if report_id else "*.txt"
        for path in fallback_dir.glob(pattern):
            content = path.read_text(encoding="utf-8")
            score = sum(1 for term in query_terms if term in content.lower())
            scored.append((score, path, content))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [SourceChunk(content=content, source=path.stem, index=idx) for idx, (_, path, content) in enumerate(scored[:k], 1)]

