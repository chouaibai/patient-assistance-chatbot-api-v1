# Evaluation

This project now has an automated evaluation dataset at `data/evaluation_cases.json`.
Use it as the source of truth for accuracy checks, then keep the table below as a readable demo summary.

Run the evaluation report:

```bash
python scripts/evaluate_nlp.py
```

The script reports:

- exact case accuracy
- field-level accuracy for language, intent, medicine, quantity, unit, dosage, form, and symptom
- every failed field with expected and actual values

To make the project more accurate, add real failed user examples to `data/evaluation_cases.json` first, then improve aliases or rules until the report gets better.

## Manual Summary

This table is a small manual evaluation set for the MVP demo. It checks that the rule-based pipeline handles French, Darija, Arabic, and mixed requests.

| # | Test sentence | Expected intent | Expected medicine | Expected quantity | Notes |
|---|---|---|---|---:|---|
| 1 | bghit 2 boites doliprane | medication_request | Doliprane | 2 | Core Darija + French demo |
| 2 | avez-vous amoxicilline 500mg ? | availability_question | Amoxicilline | - | Extracts dosage 500mg |
| 3 | بغيت دواء للسخانة | symptom_request | - | - | Extracts fever symptom |
| 4 | 3 qras paracetamol | medication_request | Paracetamol | 3 | Darija unit qras |
| 5 | je veux 2 boites de doliprane | medication_request | Doliprane | 2 | French request |
| 6 | wach kayn augmentin sirop | availability_question | Augmentin | - | Darija availability |
| 7 | هل يوجد أموكسيسيلين 500 | availability_question | Amoxicilline | - | Arabic availability; dosage may need mg unit |
| 8 | je cherche sirop pour la toux | symptom_request | - | - | Extracts cough and syrup form |
| 9 | بغيت علبتين من دوليبران | medication_request | Doliprane | 2 | Arabic quantity word |
| 10 | kayn ventoline spray ? | availability_question | Ventoline | - | Spray form |
| 11 | je veux smecta sachet | medication_request | Smecta | - | Sachet form |
| 12 | bghit fervex | medication_request | Fervex | - | Simple fuzzy alias |
| 13 | هل كاين مالوكس | availability_question | Maalox | - | Arabic alias |
| 14 | je cherche crème douleur | symptom_request | - | - | Form + symptom, no medicine |
| 15 | ch7al dosage dyal ibuprofene 400mg | dosage_or_form_question | Ibuprofene | - | Dosage/form question |

## How to Use This During the Demo

Show that the evaluation is intentionally small and readable. Explain that the goal is not clinical accuracy; the goal is to prove that the NLP pipeline can consistently structure common multilingual patient requests.

Good demo evidence:

- The main French, Darija, and Arabic examples pass automated tests.
- The medicine list is local JSON and easy to extend.
- The rules are transparent and can be improved without retraining a model.
- The evaluation script gives measurable accuracy before and after rule or alias changes.

## Observations

- The approach works best with known medicine names and controlled spelling variants.
- Dosage extraction requires explicit units such as `mg`, `g`, or `ml`.
- Darija has many spelling variations, so the alias list should grow over time.
- This is a request-structuring system, not a clinical decision system.

## Limitations

- The medicine dataset is small and intended for demonstration only.
- The system does not verify real pharmacy stock or medicine availability.
- The NLP pipeline is rule-based, so unusual spelling or long conversations may need more rules.
- The API does not provide diagnosis, prescriptions, dosage recommendations, or treatment advice.

## Future Work

- Improve speech-to-text support for Darija, noisy recordings, and phone audio.
- Connect a real medicine database with brands, generics, forms, and availability.
- Improve Darija spelling normalization and Arabic/French transliteration.
- Train a supervised NER model later if a labeled dataset becomes available.
- Build a full web or mobile frontend for patients and pharmacists.
