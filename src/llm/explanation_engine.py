from __future__ import annotations

from src.extraction.schemas import MedicalTest, ReportRecord
from src.llm.ollama_client import OllamaClient
from src.utils.constants import DISCLAIMER


SYSTEM_PROMPT = """
You are HealthInsight AI, a careful medical report explainer.
Use beginner-friendly language. Do not diagnose. Do not prescribe medication.
Encourage users to consult qualified clinicians for medical decisions.
"""


def explain_test(test: MedicalTest, client: OllamaClient | None = None) -> str:
    client = client or OllamaClient()
    fallback = _fallback_test_explanation(test)
    response = client.generate(
        prompt=(
            f"Explain this medical report value in simple language:\n"
            f"Test: {test.test}\nValue: {test.value} {test.unit}\nReference range: {test.range or 'not provided'}\n"
            f"Status: {test.status}\n"
            "Include what it means, why it matters, whether it appears normal based on the provided range, "
            "and possible health implications. Do not diagnose."
        ),
        system=SYSTEM_PROMPT,
    )
    return response.content if response.available else fallback


def enrich_explanations(record: ReportRecord) -> ReportRecord:
    client = OllamaClient()
    for test in record.tests:
        test.explanation = explain_test(test, client)
    return record


def generate_health_summary(record: ReportRecord) -> str:
    abnormal = [test for test in record.tests if test.status in {"low", "high"}]
    context = "\n".join(
        f"- {test.test}: {test.value} {test.unit}, range {test.range or 'not provided'}, status {test.status}"
        for test in record.tests
    )
    response = OllamaClient().generate(
        prompt=(
            "Create a concise AI health summary from this report. Include executive summary, key findings, "
            "areas requiring attention, general wellness recommendations, and follow-up questions. "
            "Do not diagnose.\n\n"
            f"Patient age: {record.patient_age}\nDoctor remarks: {record.doctor_remarks or 'None'}\nTests:\n{context}"
        ),
        system=SYSTEM_PROMPT,
    )
    if response.available:
        return f"{response.content.strip()}\n\n{DISCLAIMER}"

    lines = [
        "Executive summary: The report was parsed locally and reviewed against reference ranges where available.",
        f"Key findings: {len(record.tests)} test values were extracted; {len(abnormal)} appear outside their listed ranges.",
        "Areas requiring attention: Review any high or low markers with a qualified healthcare professional.",
        "General wellness recommendations: Maintain a balanced diet, hydration, regular activity, sleep, and follow-up care.",
        "Follow-up questions: Ask your clinician what the abnormal markers mean in your personal medical context.",
        DISCLAIMER,
    ]
    return "\n\n".join(lines)


def simplify_medical_term(term: str) -> str:
    response = OllamaClient().generate(
        prompt=f"Explain the medical term `{term}` in one beginner-friendly paragraph. Do not diagnose.",
        system=SYSTEM_PROMPT,
    )
    if response.available:
        return response.content
    return f"{term}: a medical term found in reports. Ask a clinician to explain how it applies to your situation."


def nutrition_suggestions(record: ReportRecord) -> list[str]:
    suggestions = ["Prefer balanced meals with vegetables, lean protein, whole grains, and adequate hydration."]
    names = {test.test.lower(): test for test in record.tests}
    if any("glucose" in name or "hba1c" in name for name in names):
        suggestions.append("For glucose-related markers, discuss carbohydrate quality, meal timing, and activity with a clinician or dietitian.")
    if any("cholesterol" in name or "ldl" in name or "triglycerides" in name for name in names):
        suggestions.append("For lipid markers, ask about fiber intake, unsaturated fats, and reducing trans fats.")
    if any("hemoglobin" in name for name in names):
        suggestions.append("For hemoglobin-related concerns, ask whether iron, B12, folate, or other factors should be evaluated.")
    return suggestions


def follow_up_questions(record: ReportRecord) -> list[str]:
    questions = ["Which values should I discuss with my doctor first?", "Are any repeat tests recommended?"]
    for test in record.tests[:4]:
        questions.append(f"What does my {test.test} value mean for my health?")
    return questions


def _fallback_test_explanation(test: MedicalTest) -> str:
    status = {
        "normal": "within the provided reference range",
        "low": "below the provided reference range",
        "high": "above the provided reference range",
        "unknown": "not classifiable because a reference range was not available",
    }.get(test.status, "not classifiable")
    return (
        f"{test.test} is reported as {test.value} {test.unit}. Based on the listed range "
        f"({test.range or 'not provided'}), it is {status}. This marker can be useful for understanding "
        f"general health patterns, but it should be interpreted by a healthcare professional with your history. {DISCLAIMER}"
    )

