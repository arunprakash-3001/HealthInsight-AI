from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.styles import CUSTOM_CSS
from src.analytics.health_metrics import health_score, indicator_summary, normal_abnormal_counts, tests_to_dataframe
from src.dashboard.visualizations import health_score_gauge, status_bar, trend_chart
from src.extraction.medical_extractor import extract_medical_record
from src.extraction.schemas import MedicalTest, ReportRecord
from src.ingestion.document_loader import ingest_file, save_uploaded_file
from src.llm.explanation_engine import (
    enrich_explanations,
    follow_up_questions,
    generate_health_summary,
    nutrition_suggestions,
    simplify_medical_term,
)
from src.rag.qa_chain import ChatTurn, ReportQA
from src.rag.vector_store import ReportVectorStore
from src.utils.config import ensure_directories, settings
from src.utils.constants import APP_NAME, DISCLAIMER
from src.utils.report_writer import write_summary_report
from src.utils.storage import list_json_reports, load_json, save_json


st.set_page_config(page_title=APP_NAME, page_icon="🩺", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
ensure_directories()


def main() -> None:
    _init_state()
    st.sidebar.title(APP_NAME)
    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Upload Report", "Report Analysis", "AI Health Summary", "Chat With Report", "Health Dashboard"],
    )
    st.sidebar.caption("Local Ollama + RAG medical report assistant")
    st.sidebar.markdown(f"<div class='hi-disclaimer'>{DISCLAIMER}</div>", unsafe_allow_html=True)

    if page == "Home":
        home_page()
    elif page == "Upload Report":
        upload_page()
    elif page == "Report Analysis":
        analysis_page()
    elif page == "AI Health Summary":
        summary_page()
    elif page == "Chat With Report":
        chat_page()
    elif page == "Health Dashboard":
        dashboard_page()


def _init_state() -> None:
    st.session_state.setdefault("record", None)
    st.session_state.setdefault("summary", "")
    st.session_state.setdefault("chat_history", [])


def home_page() -> None:
    st.title("HealthInsight AI")
    st.subheader("AI-powered medical report explainer and healthcare assistant")
    st.write("Upload a lab report, extract key values, generate plain-language explanations, chat with report context, and visualize health indicators locally.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Formats", "PDF + Image")
    c2.metric("AI Runtime", "Ollama")
    c3.metric("RAG Store", "ChromaDB")
    c4.metric("Charts", "Plotly")
    st.markdown("### Quick Start")
    st.write("1. Upload a PDF or image report. 2. Review extracted tests. 3. Generate an AI summary. 4. Ask report-specific questions. 5. Compare trends.")
    st.info(DISCLAIMER)


def upload_page() -> None:
    st.title("Upload Report")

    uploaded = st.file_uploader(
        "Drag and drop a medical report",
        type=["pdf", "png", "jpg", "jpeg", "tiff", "bmp"]
    )

    if not uploaded:
        st.info("Upload a report to begin extraction and indexing.")
        return

    with st.spinner(
        "Validating, extracting text, parsing medical values, and indexing report context..."
    ):
        try:
            path = save_uploaded_file(uploaded)
            document = ingest_file(path)

            # DEBUG SECTION
            st.subheader("OCR Extracted Text")
            st.text_area(
                "OCR Output",
                document.text,
                height=400
            )

            record = extract_medical_record(
                document.text,
                document.metadata
            )

            record = enrich_explanations(record)

            st.session_state.record = record
            st.session_state.summary = generate_health_summary(record)

            save_json(
                record.to_dict(),
                settings.data_dir,
                f"{record.report_id}.json"
            )

            chunks = ReportVectorStore().index_report(
                record.report_id,
                document.text
            )

        except Exception as exc:
            st.error(str(exc))
            return

    st.success(
        f"Report processed successfully. Indexed {chunks} text chunks."
    )
    st.write("Report ID:", record.report_id)
    st.write("Tests Extracted:", len(record.tests))
    st.write("Chunks Indexed:", chunks)

    if document.warnings:
        st.warning(" ".join(document.warnings))

    st.json(
        {
            "metadata": document.metadata,
            "tests_extracted": len(record.tests),
            "report_id": record.report_id,
        }
    )
def analysis_page() -> None:
    record = _current_record()
    if not record:
        st.warning("Upload or load a report first.")
        _load_existing_report_widget()
        return

    st.title("Report Analysis")
    c1, c2, c3 = st.columns(3)
    c1.metric("Patient", record.patient_name)
    c2.metric("Age", record.patient_age)
    c3.metric("Tests Extracted", len(record.tests))

    df = tests_to_dataframe(record)
    if df.empty:
        st.info("No test rows were extracted from this report.")
    else:
        st.dataframe(df[["test", "value", "unit", "range", "status", "explanation"]], use_container_width=True, hide_index=True)

    if record.doctor_remarks:
        st.subheader("Doctor Remarks")
        st.write(record.doctor_remarks)


def summary_page() -> None:
    record = _current_record()
    if not record:
        st.warning("Upload or load a report first.")
        _load_existing_report_widget()
        return

    st.title("AI Health Summary")
    if st.button("Regenerate Summary"):
        with st.spinner("Generating summary locally with Ollama when available..."):
            st.session_state.summary = generate_health_summary(record)

    summary = st.session_state.summary or generate_health_summary(record)
    st.markdown(summary)
    st.subheader("Nutrition Suggestions")
    for item in nutrition_suggestions(record):
        st.write(f"- {item}")
    st.subheader("Follow-up Questions")
    for question in follow_up_questions(record):
        st.write(f"- {question}")

    report_path = write_summary_report(record, summary)
    st.download_button("Download AI Summary Report", report_path.read_text(encoding="utf-8"), file_name=report_path.name)

    term = st.text_input("Simplify a medical term")
    if term:
        st.write(simplify_medical_term(term))


def chat_page() -> None:
    record = _current_record()
    if not record:
        st.warning("Upload or load a report first.")
        _load_existing_report_widget()
        return

    st.title("Chat With Report")
    for turn in st.session_state.chat_history:
        with st.chat_message(turn["role"]):
            st.write(turn["content"])

    question = st.chat_input("Ask a question about your report")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        history = [ChatTurn(role=item["role"], content=item["content"]) for item in st.session_state.chat_history]
        with st.chat_message("assistant"):
            with st.spinner("Retrieving report context and generating answer..."):
                result = ReportQA().answer(question, report_id=record.report_id, history=history)
            st.write(result.answer)
            if result.sources:
                with st.expander("Source references"):
                    for source in result.sources:
                        st.caption(f"{source.source}: {source.content[:500]}")
        st.session_state.chat_history.append({"role": "assistant", "content": result.answer})


def dashboard_page() -> None:
    record = _current_record()
    if not record:
        st.warning("Upload or load a report first.")
        _load_existing_report_widget()
        return

    st.title("Health Dashboard")
    score = health_score(record)
    counts = normal_abnormal_counts(record)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Health Score", f"{score}/100")
    c2.metric("Normal", counts["normal"])
    c3.metric("Abnormal", counts["abnormal"])
    c4.metric("Unknown", counts["unknown"])

    left, right = st.columns([1, 1])
    left.plotly_chart(health_score_gauge(score), use_container_width=True)
    right.plotly_chart(status_bar(record), use_container_width=True)

    st.subheader("Risk Indicators")
    for item in indicator_summary(record):
        st.write(f"- {item}")

    records = _load_all_records()
    selected = st.selectbox("Trend test", sorted({test.test for rec in records for test in rec.tests}) or [""])
    st.plotly_chart(trend_chart(records, selected_test=selected if selected else None), use_container_width=True)

    if len(records) > 1:
        st.subheader("Multi-report Comparison")
        rows = []
        for rec in records:
            for test in rec.tests:
                rows.append({"report_id": rec.report_id, **test.to_dict()})
        st.dataframe(rows, use_container_width=True, hide_index=True)


def _current_record() -> ReportRecord | None:
    return st.session_state.get("record")


def _load_existing_report_widget() -> None:
    files = list_json_reports()
    if not files:
        return
    selected = st.selectbox("Load existing report", files, format_func=lambda path: path.name)
    if st.button("Load Report"):
        st.session_state.record = _record_from_dict(load_json(selected))
        st.session_state.summary = generate_health_summary(st.session_state.record)
        st.success("Report loaded.")


def _load_all_records() -> list[ReportRecord]:
    records = []
    current = _current_record()
    if current:
        records.append(current)
    for path in list_json_reports():
        try:
            record = _record_from_dict(load_json(path))
            if not any(existing.report_id == record.report_id for existing in records):
                records.append(record)
        except Exception:
            continue
    return records


def _record_from_dict(data: dict) -> ReportRecord:
    tests = [MedicalTest(**item) for item in data.get("tests", [])]
    return ReportRecord(
        report_id=data.get("report_id", pathless_id()),
        patient_name=data.get("patient_name", "Unknown"),
        patient_age=data.get("patient_age", "Unknown"),
        doctor_remarks=data.get("doctor_remarks", ""),
        tests=tests,
        metadata=data.get("metadata", {}),
        raw_text=data.get("raw_text", ""),
    )


def pathless_id() -> str:
    return "loaded_report"


if __name__ == "__main__":
    main()

