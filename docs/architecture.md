# Architecture

This MVP uses a transparent rule-based NLP pipeline. It does not train a machine learning model and does not call paid APIs.

```mermaid
flowchart LR
    A["User input"] --> B["Normalization"]
    B --> C["Language detection"]
    B --> D["Intent detection"]
    B --> E["Entity extraction"]
    E --> F["Medicine fuzzy matching"]
    C --> G["Structured JSON response"]
    D --> G
    E --> G
    F --> G
```

## Pipeline

1. **User input**: the API receives Arabic, Moroccan Darija, French, or mixed text.
2. **Normalization**: text is lowercased, Arabic diacritics are removed, common Arabic letter variants are unified, and punctuation is simplified.
3. **Language detection**: a small keyword and script detector returns labels such as `french`, `darija_french_mixed`, or `arabic_or_darija`.
4. **Intent detection**: deterministic keyword rules detect:
   - `medication_request`
   - `availability_question`
   - `symptom_request`
   - `dosage_or_form_question`
   - `unknown`
5. **Entity extraction**: regex and vocabulary rules extract quantity, unit, dosage, form, and simple symptoms.
6. **Medicine matching**: medicines are loaded from `data/medicines.json`; exact alias matching is tried first, then RapidFuzz fuzzy matching.
7. **Structured JSON output**: the API returns a clean response containing the raw text, normalized text, language, intent, confidence, entities, and safety notice.

## Why This Design Works for a Master IT Demo

- It is easy to explain because every decision is visible in the code.
- It supports multilingual examples without a training dataset.
- It is reliable for controlled demo scenarios.
- It is extensible: future versions can replace individual steps with ML models or real medical data.

## Short Presentation Talk Track

1. The API receives informal text from a patient.
2. The normalizer cleans the text while keeping Arabic, French, Darija, digits, and dosage patterns.
3. Intent and language are detected with transparent keyword rules.
4. Entities are extracted with regular expressions and small vocabularies.
5. Medicine names are matched against local JSON aliases using exact matching first, then RapidFuzz.
6. The final JSON contains useful structure plus a safety notice.

## Optional Voice Flow

The voice endpoint is optional. When Whisper is installed, the API transcribes an uploaded audio file locally and then passes the transcribed text to the same `analyze_request` pipeline. If Whisper, FFmpeg, or the model cache is not available, the endpoint returns a clear setup message instead of failing silently. On Windows, set `WHISPER_CACHE_DIR` to a writable folder such as `models\whisper`.

## Safety Scope

The system only extracts and structures user requests. It must not be used for diagnosis, prescriptions, dosage recommendations, or emergency medical advice.
