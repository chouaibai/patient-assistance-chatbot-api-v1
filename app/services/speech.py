from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path


class SpeechToTextNotConfiguredError(RuntimeError):
    """Raised when the optional speech-to-text engine is not available."""


class SpeechToTextInputError(ValueError):
    """Raised when the uploaded audio cannot be transcribed."""


class SpeechService:
    """
    Optional local Whisper speech-to-text service.

    Whisper is not part of the main dependencies because it is heavier than the
    text API stack. When installed, this service transcribes the uploaded audio
    locally and sends the text through the same NLP pipeline as `/api/analyze`.
    """

    def __init__(
        self,
        model_name: str | None = None,
        language: str | None = None,
        cache_dir: str | None = None,
    ) -> None:
        self.model_name = model_name or os.getenv("WHISPER_MODEL", "base")
        self.language = self._normalize_language(language or os.getenv("WHISPER_LANGUAGE"))
        self.cache_dir = cache_dir or os.getenv("WHISPER_CACHE_DIR")
        self.initial_prompt = os.getenv(
            "WHISPER_INITIAL_PROMPT",
            (
                "Medication request in Moroccan Darija, Arabic, or French. "
                "Medicine names may include Doliprane, Paracetamol, "
                "Amoxicilline, Ibuprofene, Augmentin, Efferalgan, Dafalgan, "
                "Smecta, Gaviscon, Spasfon, Ventoline, Aspegic, Fervex, "
                "Rhinofluimucil, Aerius, and Maalox."
            ),
        )
        self._model = None

    def transcribe(self, *, audio_bytes: bytes, filename: str | None = None) -> str:
        if not audio_bytes:
            raise SpeechToTextInputError("Uploaded audio file is empty.")

        model = self._load_whisper_model()
        audio_path = self._write_temp_audio(audio_bytes=audio_bytes, filename=filename)

        try:
            self._ensure_ffmpeg_available()
            options = {
                "fp16": False,
                "task": "transcribe",
                "temperature": 0,
                "condition_on_previous_text": False,
                "initial_prompt": self.initial_prompt,
            }
            if self.language:
                options["language"] = self.language
            result = model.transcribe(str(audio_path), **options)
        except FileNotFoundError as exc:
            raise SpeechToTextNotConfiguredError(
                "Whisper needs FFmpeg to read audio files. Install FFmpeg and make "
                "sure it is available in your PATH."
            ) from exc
        except Exception as exc:
            raise SpeechToTextInputError(
                "Whisper could not transcribe this audio file. Try a clear WAV or MP3 "
                "recording and make sure FFmpeg is installed."
            ) from exc
        finally:
            audio_path.unlink(missing_ok=True)

        text = str(result.get("text", "")).strip()
        if not text:
            name = f" from {filename}" if filename else ""
            raise SpeechToTextInputError(f"No speech was detected{name}.")
        return text

    def _load_whisper_model(self):
        try:
            import whisper
        except ImportError as exc:
            raise SpeechToTextNotConfiguredError(
                "Whisper is not installed. Run `pip install -r requirements-voice.txt` "
                "or continue using the text endpoint POST /api/analyze."
            ) from exc

        if self._model is None:
            try:
                self._model = whisper.load_model(
                    self.model_name,
                    download_root=self.cache_dir,
                )
            except PermissionError as exc:
                raise SpeechToTextNotConfiguredError(
                    "Whisper is installed, but it could not access its model cache. "
                    "Set WHISPER_CACHE_DIR to a writable folder, for example "
                    "`$env:WHISPER_CACHE_DIR=\"models\\whisper\"`, then restart the API."
                ) from exc
            except Exception as exc:
                raise SpeechToTextNotConfiguredError(
                    "Whisper is installed, but the model could not be loaded or downloaded. "
                    "Check your internet connection, FFmpeg installation, and WHISPER_CACHE_DIR."
                ) from exc
        return self._model

    def _ensure_ffmpeg_available(self) -> None:
        if shutil.which("ffmpeg"):
            return

        try:
            import imageio_ffmpeg
        except ImportError as exc:
            raise SpeechToTextNotConfiguredError(
                "Whisper needs FFmpeg to read audio files. Install `imageio-ffmpeg` "
                "with `pip install -r requirements-voice.txt` or install FFmpeg globally."
            ) from exc

        ffmpeg_path = Path(imageio_ffmpeg.get_ffmpeg_exe())
        os.environ["PATH"] = f"{ffmpeg_path.parent}{os.pathsep}{os.environ.get('PATH', '')}"

    @staticmethod
    def _normalize_language(language: str | None) -> str | None:
        if language is None:
            return None
        normalized = language.strip().lower()
        if normalized in {"", "auto", "detect", "multilingual"}:
            return None
        return normalized

    def _write_temp_audio(self, *, audio_bytes: bytes, filename: str | None = None) -> Path:
        suffix = Path(filename or "audio.wav").suffix or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(audio_bytes)
            return Path(temp_file.name)
