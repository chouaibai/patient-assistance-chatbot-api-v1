from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.models import (
    AnalyzeBatchRequest,
    AnalyzeBatchResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    HealthResponse,
    RootResponse,
)
from app.nlp.analyzer import analyze_request
from app.services.speech import (
    SpeechService,
    SpeechToTextInputError,
    SpeechToTextNotConfiguredError,
)


app = FastAPI(
    title="Arabic/Darija Patient Assistance Chatbot API",
    description=(
        "Rule-based NLP API that structures medication-related requests in "
        "Arabic, Moroccan Darija, French, and mixed text."
    ),
    version="1.0.0",
)

speech_service = SpeechService()


@app.get("/", response_model=RootResponse)
def read_root() -> RootResponse:
    """Return project metadata and available endpoints."""
    return RootResponse(
        project="Arabic/Darija Patient Assistance Chatbot API",
        description=(
            "A local MVP API that detects intent and extracts structured "
            "medication-request information without giving medical advice."
        ),
        endpoints=[
            "GET /",
            "GET /health",
            "POST /api/analyze",
            "POST /api/analyze/batch",
            "POST /api/analyze-voice",
        ],
    )


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Simple health check endpoint."""
    return HealthResponse(status="ok", service="patient-assistance-chatbot-api")


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze one text request."""
    return analyze_request(payload.text)


@app.post("/api/analyze/batch", response_model=AnalyzeBatchResponse)
def analyze_batch(payload: AnalyzeBatchRequest) -> AnalyzeBatchResponse:
    """Analyze several text requests."""
    results = [analyze_request(text) for text in payload.texts]
    return AnalyzeBatchResponse(results=results)


@app.post("/api/analyze-voice", response_model=AnalyzeResponse)
async def analyze_voice(file: UploadFile = File(...)) -> AnalyzeResponse:
    """
    Analyze an uploaded voice request.

    Voice transcription is optional and local. Configure Whisper through
    `WHISPER_MODEL`; otherwise the endpoint returns HTTP 501 with setup steps.
    """
    audio_bytes = await file.read()
    try:
        text = speech_service.transcribe(audio_bytes=audio_bytes, filename=file.filename)
    except SpeechToTextNotConfiguredError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    except SpeechToTextInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return analyze_request(text)
