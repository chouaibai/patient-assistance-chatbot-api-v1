from __future__ import annotations

from app.models import IntentLabel


_AVAILABILITY_KEYWORDS = {
    "avez vous",
    "avez-vous",
    "disponible",
    "est ce que vous avez",
    "est-ce que vous avez",
    "wach kayn",
    "wach kayna",
    "kayn",
    "kayna",
    "moujoud",
    "mawjoud",
    "dispo",
    "متوفر",
    "موجود",
    "مكينش",
    "هل يوجد",
    "هل كاين",
    "واش كاين",
    "واش كاينة",
    "كاين",
    "كاينة",
    "موجود",
    "متوفر",
}

_DOSAGE_FORM_KEYWORDS = {
    "dosage",
    "dose",
    "forme",
    "combien mg",
    "ch7al",
    "شحال",
    "الجرعه",
    "جرعه",
    "الشكل",
    "form",
    "مليغرام",
    "ميليغرام",
    "ملغ",
    "مغ",
    "غرام",
    "ملليلتر",
    "مليلتر",
    "مل",
}

_SYMPTOM_KEYWORDS = {
    "toux",
    "fièvre",
    "fievre",
    "fever",
    "douleur",
    "mal",
    "rhume",
    "lkou7a",
    "kou7a",
    "skhana",
    "s5ana",
    "سخانة",
    "السخانه",
    "سخانه",
    "السخانة",
    "حرارة",
    "كحة",
    "الكحة",
    "السعال",
    "صداع",
    "وجع",
    "زكام",
    "سخونيه",
    "سخونية",
    "الحمى",
    "حمى",
    "رشح",
    "برد",
    "الزكام",
}

_REQUEST_KEYWORDS = {
    "je veux",
    "je voudrais",
    "je cherche",
    "bghit",
    "baghi",
    "bagha",
    "bghina",
    "kanbghi",
    "kanqlb",
    "n7taj",
    "بغيت",
    "ابغيت",
    "بغينا",
    "باغي",
    "باغا",
    "كنقلب",
    "كنبغي",
    "اريد",
    "أريد",
    "احتاج",
    "عايز",
    "حاب",
    "نريد",
    "عطيني",
    "دواء",
    "دوا",
    "boite",
    "boites",
    "comprime",
    "comprimes",
    "qras",
    "9ras",
    "7bat",
    "علبه",
    "علبة",
    "علبتين",
    "اقراص",
    "قرص",
}


def detect_intent(text: str) -> IntentLabel:
    """Detect one simple intent label with deterministic priority."""
    if any(keyword in text for keyword in _AVAILABILITY_KEYWORDS):
        return "availability_question"
    if any(keyword in text for keyword in _DOSAGE_FORM_KEYWORDS):
        return "dosage_or_form_question"
    if any(keyword in text for keyword in _SYMPTOM_KEYWORDS):
        return "symptom_request"
    if any(keyword in text for keyword in _REQUEST_KEYWORDS):
        return "medication_request"
    return "unknown"
