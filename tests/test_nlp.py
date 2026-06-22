from app.nlp.analyzer import analyze_request
from app.nlp.entities import extract_dosage, extract_quantity
from app.nlp.intent import detect_intent
from app.nlp.language import detect_language
from app.nlp.medicine_matcher import extract_medicine
from app.nlp.normalizer import normalize_text


def test_language_detection_french() -> None:
    assert detect_language(normalize_text("je veux 2 boites de doliprane")) == "french"


def test_language_detection_darija_mixed() -> None:
    assert detect_language(normalize_text("bghit 2 boites doliprane")) == "darija_french_mixed"


def test_language_detection_arabic_or_darija() -> None:
    assert detect_language(normalize_text("بغيت دواء للسخانة")) == "arabic_or_darija"


def test_intent_detection_availability() -> None:
    assert detect_intent(normalize_text("avez-vous amoxicilline 500mg ?")) == "availability_question"


def test_intent_detection_symptom() -> None:
    assert detect_intent(normalize_text("بغيت دواء للسخانة")) == "symptom_request"


def test_quantity_extraction_digits() -> None:
    assert extract_quantity(normalize_text("bghit 2 boites doliprane")) == 2


def test_quantity_extraction_arabic_word() -> None:
    assert extract_quantity(normalize_text("بغيت علبتين من دوليبران")) == 2


def test_dosage_extraction_arabic_voice_style() -> None:
    assert extract_dosage(normalize_text("اموكسيسيلين 500 مليغرام")) == "500mg"


def test_medicine_extraction_doliprane() -> None:
    match = extract_medicine(normalize_text("bghit 2 boites doliprane"))
    assert match is not None
    assert match.canonical_name == "Doliprane"


def test_medicine_extraction_from_expanded_aliases() -> None:
    match = extract_medicine(normalize_text("wach kayn توبليكسيل sirop"))
    assert match is not None
    assert match.canonical_name == "Toplexil"


def test_expected_darija_demo_example() -> None:
    result = analyze_request("bghit 2 boites doliprane")
    assert result.language == "darija_french_mixed"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Doliprane"
    assert result.entities.quantity == 2
    assert result.entities.unit == "boite"


def test_expected_french_demo_example() -> None:
    result = analyze_request("avez-vous amoxicilline 500mg ?")
    assert result.language == "french"
    assert result.intent == "availability_question"
    assert result.entities.medicine_name == "Amoxicilline"
    assert result.entities.dosage == "500mg"


def test_expected_arabic_demo_example() -> None:
    result = analyze_request("بغيت دواء للسخانة")
    assert result.language == "arabic_or_darija"
    assert result.intent == "symptom_request"
    assert result.entities.medicine_name is None
    assert result.entities.symptom == "fever"


def test_expected_qras_paracetamol_example() -> None:
    result = analyze_request("3 qras paracetamol")
    assert result.language == "darija_french_mixed"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Paracetamol"
    assert result.entities.quantity == 3
    assert result.entities.unit == "qras"


def test_voice_like_darija_arabic_request_example() -> None:
    result = analyze_request("بغيت جوج علب ديال دوليبران")
    assert result.language == "arabic_or_darija"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Doliprane"
    assert result.entities.quantity == 2
    assert result.entities.unit == "boite"


def test_voice_like_availability_example() -> None:
    result = analyze_request("واش كاين اموكسيسيلين 500 مليغرام")
    assert result.language == "arabic_or_darija"
    assert result.intent == "availability_question"
    assert result.entities.medicine_name == "Amoxicilline"
    assert result.entities.dosage == "500mg"


def test_voice_like_symptom_example() -> None:
    result = analyze_request("بغيت دوا للسخونية")
    assert result.language == "arabic_or_darija"
    assert result.intent == "symptom_request"
    assert result.entities.symptom == "fever"


def test_whisper_like_noisy_darija_transcript_example() -> None:
    result = analyze_request("Brejus, deux boata, dolyprane.")
    assert result.language == "darija_french_mixed"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Doliprane"
    assert result.entities.quantity == 2
    assert result.entities.unit == "boite"


def test_expanded_dataset_french_digestive_example() -> None:
    result = analyze_request("je veux omeprazole 20mg")
    assert result.language == "french"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Omeprazole"
    assert result.entities.dosage == "20mg"


def test_expanded_dataset_arabic_allergy_example() -> None:
    result = analyze_request("بغيت كلاريتين شراب")
    assert result.language == "arabic_or_darija"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Claritine"
    assert result.entities.form == "syrup"


def test_expanded_dataset_availability_example() -> None:
    result = analyze_request("wach kayn glucophage")
    assert result.language == "darija_french_mixed"
    assert result.intent == "availability_question"
    assert result.entities.medicine_name == "Glucophage"


def test_additional_dataset_cough_syrup_example() -> None:
    result = analyze_request("bghit bronchokod sirop")
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Bronchokod"
    assert result.entities.form == "syrup"


def test_additional_dataset_skin_cream_example() -> None:
    result = analyze_request("je cherche biafine creme")
    assert result.language == "french"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Biafine"
    assert result.entities.form == "cream"


def test_additional_dataset_nasal_spray_example() -> None:
    result = analyze_request("واش كاين اوتريفين بخاخ")
    assert result.intent == "availability_question"
    assert result.entities.medicine_name == "Otrivine"
    assert result.entities.form == "spray"


def test_additional_whisper_like_alias_example() -> None:
    result = analyze_request("brejus ultralevur")
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Ultra Levure"


def test_large_dataset_painkiller_example() -> None:
    result = analyze_request("bghit gelofen")
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Gelofen"


def test_large_dataset_digestive_french_example() -> None:
    result = analyze_request("je veux tiorfan sachet")
    assert result.language == "french"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Tiorfan"
    assert result.entities.form == "sachet"


def test_large_dataset_arabic_throat_example() -> None:
    result = analyze_request("بغيت ستريبسيلز")
    assert result.language == "arabic_or_darija"
    assert result.intent == "medication_request"
    assert result.entities.medicine_name == "Strepsils"


def test_large_dataset_allergy_tablet_example() -> None:
    result = analyze_request("wach kayn singulair")
    assert result.intent == "availability_question"
    assert result.entities.medicine_name == "Singulair"
