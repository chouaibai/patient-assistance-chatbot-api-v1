# API Examples

Start the API:

```bash
uvicorn app.main:app --reload
```

Tip for Windows PowerShell: use `curl.exe` so PowerShell does not replace `curl` with `Invoke-WebRequest`.

## Health

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{
  "status": "ok",
  "service": "patient-assistance-chatbot-api"
}
```

## Darija + French Mixed

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"bghit 2 boites doliprane\"}"
```

PowerShell:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/analyze -H "Content-Type: application/json" -d "{\"text\":\"bghit 2 boites doliprane\"}"
```

Expected response:

```json
{
  "raw_text": "bghit 2 boites doliprane",
  "normalized_text": "bghit 2 boites doliprane",
  "language": "darija_french_mixed",
  "intent": "medication_request",
  "confidence": 0.88,
  "entities": {
    "medicine_name": "Doliprane",
    "matched_medicine_id": "MED001",
    "quantity": 2,
    "unit": "boite",
    "dosage": null,
    "form": null,
    "symptom": null
  },
  "safety_notice": "This system only extracts request information and does not provide medical advice, dosage recommendations, diagnosis, prescriptions, or emergency support. Always consult a qualified healthcare professional."
}
```

## French Availability Question

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"avez-vous amoxicilline 500mg ?\"}"
```

Expected fields:

```json
{
  "language": "french",
  "intent": "availability_question",
  "entities": {
    "medicine_name": "Amoxicilline",
    "matched_medicine_id": "MED003",
    "quantity": null,
    "unit": null,
    "dosage": "500mg",
    "form": null,
    "symptom": null
  }
}
```

This example is useful in the demo because it shows that `500mg` is interpreted as dosage, not as quantity.

## Arabic/Darija Symptom Request

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"بغيت دواء للسخانة\"}"
```

Expected fields:

```json
{
  "language": "arabic_or_darija",
  "intent": "symptom_request",
  "entities": {
    "medicine_name": null,
    "matched_medicine_id": null,
    "quantity": null,
    "unit": null,
    "dosage": null,
    "form": null,
    "symptom": "fever"
  }
}
```

This example is useful in the demo because the API extracts a symptom while keeping `medicine_name` as `null`. That reinforces the safety scope: the system structures the request but does not recommend medicine.

## Batch Analysis

```bash
curl -X POST http://127.0.0.1:8000/api/analyze/batch \
  -H "Content-Type: application/json" \
  -d "{\"texts\":[\"3 qras paracetamol\", \"je cherche sirop pour la toux\"]}"
```

Response shape:

```json
{
  "results": [
    {
      "raw_text": "3 qras paracetamol",
      "intent": "medication_request",
      "entities": {
        "medicine_name": "Paracetamol",
        "quantity": 3,
        "unit": "qras",
        "form": "tablet"
      }
    },
    {
      "raw_text": "je cherche sirop pour la toux",
      "intent": "symptom_request",
      "entities": {
        "form": "syrup",
        "symptom": "cough"
      }
    }
  ]
}
```

## Voice Endpoint

```bash
curl -X POST http://127.0.0.1:8000/api/analyze-voice \
  -F "file=@sample.wav"
```

Voice is optional. To enable it:

```bash
pip install -r requirements-voice.txt
```

`requirements-voice.txt` also installs `imageio-ffmpeg`, so the API can use a bundled FFmpeg binary. If you already have global FFmpeg installed, that also works. Then optionally choose a Whisper model and language before restarting the API.

PowerShell example:

```powershell
$env:WHISPER_MODEL="small"
$env:WHISPER_LANGUAGE="auto"
$env:WHISPER_CACHE_DIR="models\whisper"
uvicorn app.main:app --reload
```

The endpoint accepts common audio formats such as WAV, MP3, and M4A. It transcribes the audio locally with Whisper, then analyzes the resulting text with the same NLP pipeline used by `POST /api/analyze`.

For multilingual recordings:

- Use `auto` for Darija, Arabic, French, and mixed speech.
- Use `ar` only if the recording is clearly Arabic-only.
- Use `fr` only if the recording is clearly French-only.
- Prefer the `small` model over `base` if your computer can handle it.

If voice is not configured, the endpoint returns HTTP 501 with a clear explanation.
