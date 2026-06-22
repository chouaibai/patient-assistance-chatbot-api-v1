import builtins

import pytest

from app.services.speech import (
    SpeechService,
    SpeechToTextInputError,
    SpeechToTextNotConfiguredError,
)


def test_speech_service_reports_missing_whisper_dependency(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "whisper":
            raise ImportError("Whisper is not installed")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    service = SpeechService()

    with pytest.raises(SpeechToTextNotConfiguredError):
        service.transcribe(audio_bytes=b"fake-audio", filename="sample.wav")


def test_speech_service_rejects_empty_audio() -> None:
    service = SpeechService()

    with pytest.raises(SpeechToTextInputError):
        service.transcribe(audio_bytes=b"", filename="empty.wav")


def test_speech_service_returns_whisper_text(monkeypatch: pytest.MonkeyPatch) -> None:
    captured_options: dict[str, object] = {}

    class FakeWhisperModel:
        def transcribe(self, audio_path: str, **options) -> dict[str, str]:
            captured_options.update(options)
            return {"text": "bghit 2 boites doliprane"}

    service = SpeechService(model_name="base", language="auto")
    monkeypatch.setattr(service, "_load_whisper_model", lambda: FakeWhisperModel())
    monkeypatch.setattr(service, "_ensure_ffmpeg_available", lambda: None)

    text = service.transcribe(audio_bytes=b"fake-audio", filename="sample.wav")

    assert text == "bghit 2 boites doliprane"
    assert "language" not in captured_options
    assert captured_options["task"] == "transcribe"
    assert captured_options["temperature"] == 0


def test_speech_service_normalizes_auto_language_to_none() -> None:
    service = SpeechService(language="auto")

    assert service.language is None


def test_speech_service_wraps_model_cache_permission_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service = SpeechService(model_name="base")

    def fake_load_model():
        raise SpeechToTextNotConfiguredError("Whisper cache is not writable.")

    monkeypatch.setattr(service, "_load_whisper_model", fake_load_model)

    with pytest.raises(SpeechToTextNotConfiguredError):
        service.transcribe(audio_bytes=b"fake-audio", filename="sample.wav")


def test_speech_service_wraps_transcription_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FailingWhisperModel:
        def transcribe(self, audio_path: str, **options) -> dict[str, str]:
            raise RuntimeError("bad audio")

    service = SpeechService(model_name="base")
    monkeypatch.setattr(service, "_load_whisper_model", lambda: FailingWhisperModel())
    monkeypatch.setattr(service, "_ensure_ffmpeg_available", lambda: None)

    with pytest.raises(SpeechToTextInputError):
        service.transcribe(audio_bytes=b"fake-audio", filename="sample.wav")
