from __future__ import annotations

from app.models import AnalyzeResponse, ExtractedEntities, SAFETY_NOTICE
from app.nlp.entities import (
    extract_dosage,
    extract_form,
    extract_quantity,
    extract_symptom,
    extract_unit,
)
from app.nlp.intent import detect_intent
from app.nlp.language import detect_language
from app.nlp.medicine_matcher import extract_medicine
from app.nlp.normalizer import normalize_text


def _compute_confidence(
    *,
    intent: str,
    medicine_score: float | None,
    quantity: int | None,
    unit: str | None,
    dosage: str | None,
    form: str | None,
    symptom: str | None,
) -> float:
    """Small transparent heuristic suitable for an MVP demo."""
    score = 0.15
    if intent != "unknown":
        score += 0.25
    if medicine_score is not None:
        score += 0.35 * medicine_score
    if quantity is not None:
        score += 0.08
    if unit is not None:
        score += 0.05
    if dosage is not None:
        score += 0.07
    if form is not None:
        score += 0.05
    if symptom is not None:
        score += 0.10
    return round(min(score, 1.0), 2)


def analyze_request(text: str) -> AnalyzeResponse:
    """Run the full rule-based NLP pipeline for one request.

    This function is the best place to explain the project during a demo:
    each line maps to one pipeline step in the architecture document.
    """
    normalized_text = normalize_text(text)
    language = detect_language(normalized_text)
    intent = detect_intent(normalized_text)
    medicine = extract_medicine(normalized_text)
    quantity = extract_quantity(normalized_text)
    unit = extract_unit(normalized_text)
    dosage = extract_dosage(normalized_text)
    form = extract_form(normalized_text)
    symptom = extract_symptom(normalized_text)

    entities = ExtractedEntities(
        medicine_name=medicine.canonical_name if medicine else None,
        matched_medicine_id=medicine.id if medicine else None,
        medicine_match_score=round(medicine.score, 2) if medicine else None,
        medicine_matched_alias=medicine.matched_alias if medicine else None,
        quantity=quantity,
        unit=unit,
        dosage=dosage,
        form=form,
        symptom=symptom,
    )

    confidence = _compute_confidence(
        intent=intent,
        medicine_score=medicine.score if medicine else None,
        quantity=quantity,
        unit=unit,
        dosage=dosage,
        form=form,
        symptom=symptom,
    )

    return AnalyzeResponse(
        raw_text=text,
        normalized_text=normalized_text,
        language=language,
        intent=intent,
        confidence=confidence,
        entities=entities,
        safety_notice=SAFETY_NOTICE,
    )
