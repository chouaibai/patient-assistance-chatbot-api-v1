# Arabic/Darija Patient Assistance Chatbot API

A local FastAPI MVP that structures medication-related requests written in Arabic, Moroccan Darija, French, or mixed language.

The project is intentionally simple: it does not train a machine learning model, does not use a database, and does not require a paid API. It uses clear rule-based NLP plus RapidFuzz medicine matching so the behavior is easy to explain during a Master IT demo.

## Problem Context

In Morocco, patients often describe pharmacy needs using a mix of Moroccan Darija, Arabic, and French. A useful assistant should understand messages such as `bghit 2 boites doliprane`, `avez-vous amoxicilline 500mg ?`, or `بغيت دواء للسخانة` and convert them into structured information.

This project focuses only on request understanding. It does not diagnose, prescribe, recommend dosage, or replace a healthcare professional.

## Objectives

- Accept Arabic, Darija, French, and mixed-language text.
- Detect the request intent.
- Extract medicine name, quantity, unit, dosage, medicine form, and simple symptom when available.
- Match medicine names using local aliases and fuzzy matching.
- Return clean JSON for a future chatbot, pharmacy interface, or mobile app.
- Keep the solution local, explainable, testable, and easy to present.

## Features

- FastAPI backend with automatic Swagger documentation.
- Rule-based normalization, language detection, intent detection, and entity extraction.
- RapidFuzz medicine matching from `data/medicines.json`.
- Single-text and batch analysis endpoints.
- Optional local voice endpoint using Whisper when voice dependencies are installed.
- Streamlit demo interface for a quick visual presentation.
- Pytest coverage for API endpoints and NLP examples.
- Documentation for architecture, API examples, and evaluation.

## Architecture

```mermaid
flowchart LR
    A["User text"] --> B["Normalize text"]
    B --> C["Detect language"]
    B --> D["Detect intent"]
    B --> E["Extract entities"]
    B --> F["Match medicine with aliases + RapidFuzz"]
    C --> G["Structured JSON response"]
    D --> G
    E --> G
    F --> G
```

## Demo Scenario

Use this flow to present the project in under 7 minutes:

1. Start with the problem: Moroccan patients mix Darija, Arabic, and French when asking for medicines.
2. Open Swagger at `http://127.0.0.1:8000/docs` and show the available endpoints.
3. Test `GET /health` to prove the API is running.
4. Test `POST /api/analyze` with `bghit 2 boites doliprane`; point out language, intent, medicine, quantity, and unit.
5. Test `avez-vous amoxicilline 500mg ?`; point out availability intent and dosage extraction.
6. Test `بغيت دواء للسخانة`; point out symptom detection and that no medicine advice is given.
7. Open the Streamlit demo and click the French, Darija, and Arabic examples.
8. Finish by showing `docs/architecture.md`, the tests, and the safety disclaimer.

Suggested one-sentence conclusion: "This MVP is not a medical advisor; it is a multilingual request-understanding API that converts messy patient text into structured JSON."

## Project Structure

```text
patient-assistance-chatbot-api/
|-- app/
|   |-- main.py
|   |-- models.py
|   |-- nlp/
|   |-- services/
|-- data/
|   |-- medicines.json
|-- demo/
|   |-- streamlit_app.py
|-- docs/
|   |-- api_examples.md
|   |-- architecture.md
|   |-- evaluation.md
|-- tests/
|   |-- test_api.py
|   |-- test_nlp.py
|-- requirements.txt
|-- requirements-voice.txt
|-- pytest.ini
|-- README.md
|-- .gitignore
|-- run.sh
```

## Installation

```bash
cd patient-assistance-chatbot-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
cd patient-assistance-chatbot-api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

Then open:

- API home: http://127.0.0.1:8000/
- Swagger docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Run Tests

```bash
pytest
```

## Run NLP Evaluation

The project includes a labeled accuracy set in `data/evaluation_cases.json`.
Run it whenever you add aliases, rules, or new demo examples:

```bash
python scripts/evaluate_nlp.py
```

The report shows exact case accuracy plus field-level accuracy for language,
intent, medicine, quantity, dosage, form, and symptom extraction.

## Run the Streamlit Demo

Start FastAPI first, then in another terminal:

```bash
streamlit run demo/streamlit_app.py
```

## Optional Voice Setup

The main project works with text. Voice is optional and uses local Whisper speech-to-text, which is a better future-facing choice for Darija and mixed Arabic/French speech.

1. Install the optional voice dependency:

```bash
pip install -r requirements-voice.txt
```

2. FFmpeg support is included through `imageio-ffmpeg` in `requirements-voice.txt`. If you already have global FFmpeg installed, the API can use that too.

3. Optional: choose the Whisper model size. If you do not set this, the API uses `base`.

PowerShell example:

```powershell
$env:WHISPER_MODEL="small"
$env:WHISPER_LANGUAGE="auto"
$env:WHISPER_CACHE_DIR="models\whisper"
uvicorn app.main:app --reload
```

Recommended settings:

- Use `WHISPER_LANGUAGE="auto"` for Darija, French, Arabic, and mixed-language audio.
- Use `WHISPER_LANGUAGE="ar"` only for clearly Arabic-only audio.
- Use `WHISPER_LANGUAGE="fr"` only for clearly French-only audio.
- Use `WHISPER_MODEL="small"` if your machine can handle it; it is usually better than `base` for mixed speech and medicine names.

The first run may download the Whisper model. `WHISPER_CACHE_DIR` keeps the downloaded model in a writable project-local folder; `models/` is ignored by Git.

4. Open Swagger and test:

```text
POST /api/analyze-voice
```

Upload an audio file such as `.wav`, `.mp3`, or `.m4a`. The endpoint transcribes the audio, then sends the recognized text through the same NLP pipeline as `POST /api/analyze`.

If Whisper or FFmpeg support is not installed, the endpoint returns HTTP 501 with setup instructions. This keeps the MVP reliable even when voice is not configured.

## API Examples

### Analyze One Text

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"bghit 2 boites doliprane\"}"
```

PowerShell:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/analyze -H "Content-Type: application/json" -d "{\"text\":\"bghit 2 boites doliprane\"}"
```

Example response:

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
    "medicine_match_score": 1.0,
    "medicine_matched_alias": "doliprane",
    "quantity": 2,
    "unit": "boite",
    "dosage": null,
    "form": null,
    "symptom": null
  },
  "safety_notice": "This system only extracts request information and does not provide medical advice, dosage recommendations, diagnosis, prescriptions, or emergency support. Always consult a qualified healthcare professional."
}
```

### Batch Analyze

```bash
curl -X POST http://127.0.0.1:8000/api/analyze/batch \
  -H "Content-Type: application/json" \
  -d "{\"texts\":[\"3 qras paracetamol\", \"بغيت دواء للسخانة\"]}"
```

## Example Inputs and Expected Outputs

| Input | Language | Intent | Medicine | Quantity | Unit | Dosage | Symptom |
|---|---|---|---|---:|---|---|---|
| bghit 2 boites doliprane | darija_french_mixed | medication_request | Doliprane | 2 | boite | - | - |
| avez-vous amoxicilline 500mg ? | french | availability_question | Amoxicilline | - | - | 500mg | - |
| بغيت دواء للسخانة | arabic_or_darija | symptom_request | - | - | - | - | fever |
| 3 qras paracetamol | darija_french_mixed | medication_request | Paracetamol | 3 | qras | - | - |

## Main Endpoints

- `GET /`: project metadata.
- `GET /health`: health check.
- `POST /api/analyze`: analyze one text.
- `POST /api/analyze/batch`: analyze many texts.
- `POST /api/analyze-voice`: optional local voice analysis with Whisper.

## Limitations

- The medicine list is demo data, not a real medical database.
- Darija spelling is highly variable; aliases should be expanded over time.
- Intent detection is keyword-based and optimized for common demo examples.
- Dosage extraction only detects explicit dosage units such as `500mg`, `1 g`, and `250mg/5ml`.
- The system does not verify medicine availability.
- Accuracy is measured with `data/evaluation_cases.json`; keep adding real failed examples there before tuning rules.

## Safety Disclaimer

This API only extracts and structures request information. It does not provide medical advice, dosage recommendations, diagnosis, prescriptions, emergency support, or treatment decisions. Users must consult qualified healthcare professionals for medical questions.

## Future Improvements

- Better speech-to-text coverage for Darija and noisy phone audio.
- Voice upload support in the Streamlit interface.
- Real medicine database with brands, generics, forms, and availability.
- Supervised NER model once labeled data is available.
- Better Darija spelling normalization and transliteration.
- Web, mobile, or pharmacy-dashboard frontend.
- Authentication, logging, and production deployment configuration.
