# HealthInsight AI Architecture

HealthInsight AI is a local-first medical report explainer that turns uploaded PDFs and images into extracted medical observations, plain-language summaries, RAG-backed chat answers, analytics, and downloadable reports. It is designed for portfolio review, local demos, and safe experimentation with Ollama models.

> Medical safety note: HealthInsight AI explains report content and highlights values that may need attention. It never diagnoses, prescribes, or replaces clinicians.

## System Architecture

```mermaid
flowchart TD
    U["User"] --> UI["Streamlit UI"]
    UI --> UP["Upload Handler"]
    UP --> VAL["File Validator"]
    VAL --> TXT["Text + OCR Extraction"]
    TXT --> META["Metadata Extraction"]
    TXT --> MED["Medical Data Extractor"]
    MED --> STORE["JSON Report Store"]
    MED --> ANA["Analytics Engine"]
    TXT --> CHUNK["Document Chunker"]
    CHUNK --> EMB["Ollama Embeddings"]
    EMB --> CHROMA["ChromaDB Vector Store"]
    UI --> CHAT["Chat Controller"]
    CHAT --> RET["Retriever"]
    RET --> CHROMA
    CHAT --> LLM["Ollama LLM"]
    MED --> EXPLAIN["Explanation Engine"]
    EXPLAIN --> LLM
    LLM --> UI
    ANA --> VIZ["Plotly Dashboard"]
    VIZ --> UI
    STORE --> DL["Downloadable Summary"]
```

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Ingestion
    participant Extraction
    participant RAG
    participant Ollama
    participant Chroma
    participant Analytics

    User->>Streamlit: Upload PDF or image
    Streamlit->>Ingestion: Validate and save file
    Ingestion->>Ingestion: Extract PDF text or OCR image pages
    Ingestion->>Extraction: Send raw text and metadata
    Extraction->>Extraction: Parse patient fields and tests
    Extraction->>RAG: Chunk report text
    RAG->>Ollama: Generate embeddings
    RAG->>Chroma: Persist vector index
    Extraction->>Ollama: Generate explanations and summary
    Extraction->>Analytics: Score metrics and trends
    Analytics->>Streamlit: Plotly charts and indicators
    User->>Streamlit: Ask report question
    Streamlit->>RAG: Retrieve relevant chunks
    RAG->>Ollama: Answer only from context
    Ollama->>Streamlit: Answer with source citations
```

## Folder Structure

```text
healthinsight-ai/
├── app/                         Streamlit page helpers and UI components
├── assets/                      Generated mockups, screenshots, and static assets
├── data/                        Sample reports and local structured report records
├── docs/                        Architecture, wireframes, deployment, testing, resume docs
├── uploads/                     User-uploaded source documents
├── reports/                     Downloadable generated AI summary reports
├── models/                      Local model notes/placeholders
├── vectorstore/                 Persistent ChromaDB indexes
├── src/
│   ├── ingestion/               Upload validation, PDF/image parsing, OCR
│   ├── extraction/              Medical entity and lab result extraction
│   ├── rag/                     Chunking, vector indexing, retrieval, QA chain
│   ├── llm/                     Ollama client wrappers and prompt logic
│   ├── dashboard/               Plotly visualizations and dashboard helpers
│   ├── analytics/               Health score, trend, comparison logic
│   └── utils/                   Config, constants, storage, safety text
├── tests/                       Unit and integration tests
├── requirements.txt             Python dependencies
├── README.md                    Main GitHub-ready documentation
└── app.py                       Streamlit app entrypoint
```

## Technology Justification

| Layer | Choice | Why |
|---|---|---|
| Frontend | Streamlit | Fast local app development, excellent upload widgets, chart support, low operational overhead |
| Backend | Python modules | Natural fit for medical document processing, RAG orchestration, analytics, and testing |
| LLM runtime | Ollama | Local-first privacy posture with no report text sent to cloud APIs |
| RAG framework | LangChain | Mature abstractions for chunking, embeddings, vector stores, and retrieval workflows |
| Vector DB | ChromaDB | Simple persistent local vector store for portfolio demos and local deployments |
| PDF text | PyMuPDF + pdfplumber | PyMuPDF is fast; pdfplumber is useful for tables and fallback extraction |
| OCR | pytesseract | Common local OCR engine for scanned PDFs and uploaded report images |
| Analytics | Pandas + NumPy | Reliable tabular normalization, scoring, comparisons, and trend calculations |
| Visualization | Plotly | Interactive charts that work well inside Streamlit |

## Clean Architecture Boundaries

- `src/ingestion`: knows files, MIME types, OCR, and raw text extraction. It does not call the LLM.
- `src/extraction`: turns raw text into structured medical records. It stays deterministic where possible.
- `src/rag`: owns chunks, embeddings, vector index persistence, retrieval, and context-bounded QA.
- `src/llm`: owns prompts, model selection, and graceful fallback when Ollama is unavailable.
- `src/analytics`: computes indicators, scores, trends, and comparisons from structured records.
- `src/dashboard`: converts analytics outputs into Plotly figures and UI-ready tables.
- `app.py` and `app/`: orchestrate user flows and presentation only.

## Development Roadmap

1. Architecture and UI design
   - Define system boundaries, data flow, safety rules, and page wireframes.
2. Ingestion MVP
   - Validate uploaded files, extract text from PDFs/images, handle OCR fallback and corrupt files.
3. Structured extraction
   - Parse patient metadata, lab rows, reference ranges, and doctor remarks into JSON.
4. RAG and chat
   - Chunk reports, index in ChromaDB, retrieve context, answer with citations and session history.
5. Explanation engine
   - Generate beginner-friendly explanations and disclaimers without diagnosing.
6. Dashboard and analytics
   - Flag abnormal values, compute health score, compare reports, and visualize trends.
7. Advanced features
   - Medical term simplifier, nutrition suggestions, follow-up questions, downloadable summaries.
8. Testing and docs
   - Unit/integration tests, sample data, setup/deployment guide, resume content.

