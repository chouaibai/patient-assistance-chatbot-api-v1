import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.main import app
from app.services.speech import SpeechToTextNotConfiguredError


client = TestClient(app)

ARABIC_FEVER_TEXT = "\u0628\u063a\u064a\u062a \u062f\u0648\u0627\u0621 \u0644\u0644\u0633\u062e\u0627\u0646\u0629"

DEMO_CASES = [
    (
        "bghit 2 boites doliprane",
        "darija_french_mixed",
        "medication_request",
        {"medicine_name": "Doliprane", "quantity": 2, "unit": "boite"},
    ),
    (
        "avez-vous amoxicilline 500mg ?",
        "french",
        "availability_question",
        {"medicine_name": "Amoxicilline", "dosage": "500mg"},
    ),
    (
        ARABIC_FEVER_TEXT,
        "arabic_or_darija",
        "symptom_request",
        {"medicine_name": None, "symptom": "fever"},
    ),
    (
        "3 qras paracetamol",
        "darija_french_mixed",
        "medication_request",
        {
            "medicine_name": "Paracetamol",
            "quantity": 3,
            "unit": "qras",
            "form": "tablet",
        },
    ),
]


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_root_endpoint_lists_available_endpoints() -> None:
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["project"] == "Arabic/Darija Patient Assistance Chatbot API"
    assert "POST /api/analyze" in payload["endpoints"]


def test_analyze_endpoint() -> None:
    response = client.post("/api/analyze", json={"text": "bghit 2 boites doliprane"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["language"] == "darija_french_mixed"
    assert payload["intent"] == "medication_request"
    assert payload["entities"]["medicine_name"] == "Doliprane"
    assert payload["entities"]["quantity"] == 2
    assert payload["entities"]["unit"] == "boite"
    assert "medical advice" in payload["safety_notice"]


def test_analyze_batch_endpoint() -> None:
    response = client.post(
        "/api/analyze/batch",
        json={"texts": ["avez-vous amoxicilline 500mg ?", ARABIC_FEVER_TEXT]},
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["results"]) == 2
    assert payload["results"][0]["entities"]["medicine_name"] == "Amoxicilline"
    assert payload["results"][0]["entities"]["dosage"] == "500mg"
    assert payload["results"][1]["entities"]["symptom"] == "fever"


@pytest.mark.parametrize(
    ("text", "expected_language", "expected_intent", "expected_entities"),
    DEMO_CASES,
)
def test_presentation_demo_examples_via_api(
    text: str,
    expected_language: str,
    expected_intent: str,
    expected_entities: dict[str, object],
) -> None:
    response = client.post("/api/analyze", json={"text": text})
    assert response.status_code == 200
    payload = response.json()

    assert payload["language"] == expected_language
    assert payload["intent"] == expected_intent
    assert 0 <= payload["confidence"] <= 1
    for key, expected_value in expected_entities.items():
        assert payload["entities"][key] == expected_value
    assert "does not provide medical advice" in payload["safety_notice"]


def test_voice_endpoint_returns_not_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeSpeechService:
        def transcribe(self, *, audio_bytes: bytes, filename: str | None = None) -> str:
            raise SpeechToTextNotConfiguredError("Whisper is not installed.")

    monkeypatch.setattr(main_module, "speech_service", FakeSpeechService())

    response = client.post(
        "/api/analyze-voice",
        files={"file": ("sample.wav", b"fake-audio", "audio/wav")},
    )
    assert response.status_code == 501
    assert "Whisper is not installed" in response.json()["detail"]


def test_voice_endpoint_analyzes_transcribed_text(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeSpeechService:
        def transcribe(self, *, audio_bytes: bytes, filename: str | None = None) -> str:
            return "bghit 2 boites doliprane"

    monkeypatch.setattr(main_module, "speech_service", FakeSpeechService())

    response = client.post(
        "/api/analyze-voice",
        files={"file": ("sample.wav", b"fake-audio", "audio/wav")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["raw_text"] == "bghit 2 boites doliprane"
    assert payload["intent"] == "medication_request"
    assert payload["entities"]["medicine_name"] == "Doliprane"
