# Local Deployment Guide

## Prerequisites

- Python 3.10 or newer
- Ollama installed and running
- Tesseract OCR installed locally for scanned reports and images

## Setup

```bash
cd healthinsight-ai
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull llama3.1
ollama pull nomic-embed-text
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_MODEL` | `llama3.1` | Chat and summarization model |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Local embedding model |
| `CHROMA_DIR` | `vectorstore` | Persistent vector DB location |
| `TESSERACT_CMD` | empty | Optional path to `tesseract.exe` on Windows |

## Notes

- HealthInsight AI stores uploaded reports locally in `uploads/`.
- Extracted JSON and generated summaries are stored in `data/` and `reports/`.
- No report content is sent to cloud APIs by default.

