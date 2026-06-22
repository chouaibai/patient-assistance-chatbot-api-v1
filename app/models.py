from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


SAFETY_NOTICE = (
    "This system only extracts request information and does not provide "
    "medical advice, dosage recommendations, diagnosis, prescriptions, or "
    "emergency support. Always consult a qualified healthcare professional."
)

IntentLabel = Literal[
    "medication_request",
    "availability_question",
    "symptom_request",
    "dosage_or_form_question",
    "unknown",
]


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, examples=["bghit 2 boites doliprane"])

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be blank")
        return value


class AnalyzeBatchRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1)

    @field_validator("texts")
    @classmethod
    def texts_must_not_be_blank(cls, value: list[str]) -> list[str]:
        if any(not item.strip() for item in value):
            raise ValueError("texts must not contain blank items")
        return value


class ExtractedEntities(BaseModel):
    medicine_name: str | None = None
    matched_medicine_id: str | None = None
    medicine_match_score: float | None = Field(default=None, ge=0.0, le=1.0)
    medicine_matched_alias: str | None = None
    quantity: int | None = None
    unit: str | None = None
    dosage: str | None = None
    form: str | None = None
    symptom: str | None = None


class AnalyzeResponse(BaseModel):
    raw_text: str
    normalized_text: str
    language: str
    intent: IntentLabel
    confidence: float = Field(..., ge=0.0, le=1.0)
    entities: ExtractedEntities
    safety_notice: str = SAFETY_NOTICE


class AnalyzeBatchResponse(BaseModel):
    results: list[AnalyzeResponse]


class RootResponse(BaseModel):
    project: str
    description: str
    endpoints: list[str]


class HealthResponse(BaseModel):
    status: str
    service: str
