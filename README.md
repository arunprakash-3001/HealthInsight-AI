# HealthInsight AI

AI-Powered Medical Report Explainer and Healthcare Assistant

HealthInsight AI is a local-first Streamlit application that accepts medical reports in PDF and image formats, extracts medical values, explains them in simple language, creates AI summaries, supports chat with report context through RAG, and visualizes health indicators with Plotly.

![UI mockup](assets/ui_mockup.svg)

> This application is not a substitute for professional medical advice.

## Features

- PDF, scanned PDF, and image upload
- File validation and metadata extraction
- OCR with pytesseract for scanned reports and images
- Medical data extraction into structured JSON
- Plain-language value explanations without diagnoses
- RAG pipeline with LangChain, Ollama embeddings, and ChromaDB
- ChatGPT-style report chat with session history and source citations
- Health dashboard with normal/abnormal analysis, health score, trends, and comparison
- Nutrition suggestions, medical term simplifier, follow-up questions, and downloadable AI summary reports
- Unit tests, sample synthetic report, architecture docs, deployment guide, and resume content

## Tech Stack

- Frontend: Streamlit
- Backend: Python
- AI: Ollama, LangChain
- Vector database: ChromaDB
- Document processing: PyMuPDF, pdfplumber, pytesseract
- Visualization: Plotly
- Utilities: Pandas, NumPy

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full architecture diagram, data flow diagram, technology justification, folder structure, clean architecture boundaries, and roadmap.

See [docs/UI_WIREFRAMES.md](docs/UI_WIREFRAMES.md) for page wireframes.

## Folder and File Guide

```text
healthinsight-ai/
├── app/                         Streamlit UI helpers
│   ├── __init__.py              Marks app helpers as a package
│   └── styles.py                Custom CSS for the healthcare dashboard theme
├── assets/
│   └── ui_mockup.svg            Portfolio-ready UI mockup image
├── data/
│   └── sample_report.txt        Synthetic sample report for demos and tests
├── docs/
│   ├── ARCHITECTURE.md          Architecture, data flow, folder structure, roadmap
│   ├── DEPLOYMENT.md            Local setup and Ollama deployment guide
│   ├── RESUME.md                ATS-friendly resume content
│   ├── TESTING.md               Testing strategy and commands
│   └── UI_WIREFRAMES.md         Streamlit page wireframes
├── uploads/                     Local uploaded reports, ignored by Git
├── reports/                     Downloadable generated summaries, ignored by Git
├── models/
│   └── README.md                Ollama model notes
├── vectorstore/                 ChromaDB persistent vector indexes, ignored by Git
├── src/
│   ├── ingestion/
│   │   ├── document_loader.py   PDF/image text extraction, OCR fallback, metadata handling
│   │   └── validators.py        Upload extension, size, and empty-file validation
│   ├── extraction/
│   │   ├── medical_extractor.py Regex-assisted patient/test extraction and status classification
│   │   └── schemas.py           ReportRecord and MedicalTest dataclasses
│   ├── rag/
│   │   ├── chunking.py          Overlapping text chunk creation
│   │   ├── qa_chain.py          Context-only report question answering with citations
│   │   └── vector_store.py      ChromaDB indexing/retrieval with local fallback chunks
│   ├── llm/
│   │   ├── explanation_engine.py Test explanations, summaries, simplifier, suggestions
│   │   └── ollama_client.py     Ollama LangChain wrapper with graceful fallback
│   ├── dashboard/
│   │   └── visualizations.py    Plotly gauge, bar chart, and trend chart functions
│   ├── analytics/
│   │   └── health_metrics.py    Health score, normal/abnormal counts, comparison logic
│   └── utils/
│       ├── config.py            Paths, model names, environment configuration
│       ├── constants.py         App constants, disclaimer, supported formats
│       ├── report_writer.py     Downloadable summary report writer
│       └── storage.py           JSON persistence and report listing
├── tests/                       Unit and integration-oriented tests
├── requirements.txt             Python dependencies
├── README.md                    Main project documentation
└── app.py                       Streamlit application entrypoint
```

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

If Tesseract is not on your PATH, set `TESSERACT_CMD` to the full path of `tesseract.exe`.

## Local Usage

1. Open the Streamlit app.
2. Go to `Upload Report`.
3. Upload a PDF, scanned PDF, or image report.
4. Review extracted values in `Report Analysis`.
5. Generate or download a summary in `AI Health Summary`.
6. Ask report-specific questions in `Chat With Report`.
7. Explore trends and risk indicators in `Health Dashboard`.

## Example Questions

- What does my hemoglobin level mean?
- What values are abnormal?
- Summarize my report.
- Which health indicators need attention?
- What questions should I ask my doctor?

## Testing

```bash
pytest
```

## Safety Guardrails

- Answers are constrained to retrieved report context in chat.
- The assistant includes a medical advice disclaimer.
- Prompts explicitly prohibit diagnosis and prescribing.
- Local Ollama execution keeps report text off cloud APIs by default.

## Resume Content

See [docs/RESUME.md](docs/RESUME.md).

