from __future__ import annotations

import re


_ARABIC_NUMBER_WORDS = {
    "واحد": 1,
    "واحدة": 1,
    "علبه": 1,
    "علبة": 1,
    "جوج": 2,
    "زوج": 2,
    "اثنين": 2,
    "اتنين": 2,
    "اثنان": 2,
    "علبتين": 2,
    "حبتين": 2,
    "ثلاثة": 3,
    "ثلاثه": 3,
    "ثلاته": 3,
    "ثلاتة": 3,
    "اربعة": 4,
    "اربعه": 4,
    "خمسة": 5,
    "خمسه": 5,
    "واحده": 1,
    "واحد": 1,
    "wahed": 1,
    "wahd": 1,
    "une": 1,
    "un": 1,
    "جوج": 2,
    "jouj": 2,
    "juj": 2,
    "zoj": 2,
    "zooj": 2,
    "deux": 2,
    "ثلاثة": 3,
    "tlata": 3,
    "talata": 3,
    "trois": 3,
    "اربعة": 4,
    "rb3a": 4,
    "quatre": 4,
    "خمسة": 5,
    "khamsa": 5,
    "cinq": 5,
}

_ARABIC_DOSAGE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(
            r"\b(\d+(?:[.,]\d+)?)\s*(?:ميليغرام|مليغرام|ملغ|مغ)\s*(?:/|لكل)\s*"
            r"(\d+(?:[.,]\d+)?)\s*(?:مليلتر|ملليلتر|ميليلتر|مل)\b"
        ),
        "mg/ml",
    ),
    (re.compile(r"\b(\d+(?:[.,]\d+)?)\s*(?:ميليغرام|مليغرام|ملغ|مغ)\b"), "mg"),
    (re.compile(r"\b(\d+(?:[.,]\d+)?)\s*(?:غرام|غ)\b"), "g"),
    (re.compile(r"\b(\d+(?:[.,]\d+)?)\s*(?:مليلتر|ملليلتر|ميليلتر|مل)\b"), "ml"),
]

_UNIT_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bbo[iî]?tes?\b"), "boite"),
    (re.compile(r"\bboxes?\b"), "boite"),
    (re.compile(r"\bcomprim[eé]s?\b"), "tablet"),
    (re.compile(r"\btablets?\b"), "tablet"),
    (re.compile(r"\bqras\b|\b9ras\b|\b7bat\b"), "qras"),
    (re.compile(r"\bsirop\b|\bsyrup\b"), "syrup"),
    (re.compile(r"\bsachets?\b"), "sachet"),
    (re.compile(r"\bflacons?\b"), "flacon"),
    (re.compile(r"علبتين|علب|علبه|علبة"), "boite"),
    (re.compile(r"اقراص|أقراص|قرص|حبوب|حبة|حبات"), "tablet"),
    (re.compile(r"شراب"), "syrup"),
    (re.compile(r"كيس|اكياس|أكياس"), "sachet"),
]

_FORM_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\btablet\b|\btablets\b|\bcomprim[eé]s?\b|\bqras\b|\b9ras\b|\b7bat\b|قرص|اقراص|أقراص|حبوب|حبه|حبة|حبات"), "tablet"),
    (re.compile(r"\bsirop\b|\bsyrup\b|شراب"), "syrup"),
    (re.compile(r"\bsachets?\b|كيس|اكياس|أكياس"), "sachet"),
    (re.compile(r"\bcapsules?\b|\bg[eé]lules?\b|كبسول"), "capsule"),
    (re.compile(r"\bsprays?\b|بخاخ"), "spray"),
    (re.compile(r"\bcream\b|\bcr[eè]me\b|كريم|مرهم"), "cream"),
    (re.compile(r"\bdrops?\b|\bgouttes?\b|قطرات"), "drops"),
]

_SYMPTOM_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bfievre\b|\bfi[eè]vre\b|\bfever\b|\bskhana\b|\bs5ana\b|السخانه|السخانة|سخانه|سخانة|سخونيه|سخونية|حرارة|حمى|الحمى"), "fever"),
    (re.compile(r"\btoux\b|\bcough\b|\blkou7a\b|\bkou7a\b|الكحة|كحة|السعال"), "cough"),
    (re.compile(r"\brhume\b|\bcold\b|زكام|الزكام|رشح|برد"), "cold"),
    (re.compile(r"\bdouleur\b|\bpain\b|وجع|الم"), "pain"),
    (re.compile(r"\bheadache\b|\bmal de tete\b|صداع"), "headache"),
]

_DOSAGE_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:mg|g|ml|mcg|µg|ug|%)"
    r"(?:\s*/\s*\d+(?:[.,]\d+)?\s*(?:mg|g|ml|mcg|µg|ug))?\b"
)


def extract_quantity(text: str) -> int | None:
    """Extract a likely request quantity, not dosage strength."""
    for token, value in _ARABIC_NUMBER_WORDS.items():
        if token in text:
            return value

    for match in re.finditer(r"\b\d+\b", text):
        number = int(match.group())
        lookahead = text[match.end() : match.end() + 12]
        lookbehind = text[max(0, match.start() - 4) : match.start()]

        # Ignore medicine strengths such as 500mg or 250 mg.
        if re.match(
            r"\s*(mg|g|ml|mcg|ug|µg|%|ميليغرام|مليغرام|ملغ|مغ|غرام|مليلتر|ملليلتر|ميليلتر|مل)",
            lookahead,
        ):
            continue
        if "/" in lookbehind:
            continue
        if number <= 50:
            return number
    return None


def extract_unit(text: str) -> str | None:
    """Extract a quantity unit if present."""
    for pattern, unit in _UNIT_PATTERNS:
        if pattern.search(text):
            return unit
    return None


def extract_dosage(text: str) -> str | None:
    """Extract simple dosage expressions like 500mg, 1 g, or 250mg/5ml."""
    for pattern, unit in _ARABIC_DOSAGE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        first_value = match.group(1).replace(",", ".")
        if unit == "mg/ml":
            second_value = match.group(2).replace(",", ".")
            return f"{first_value}mg/{second_value}ml"
        return f"{first_value}{unit}"

    match = _DOSAGE_RE.search(text)
    if not match:
        return None
    return re.sub(r"\s+", "", match.group()).replace(",", ".")


def extract_form(text: str) -> str | None:
    """Extract common medicine forms."""
    for pattern, form in _FORM_PATTERNS:
        if pattern.search(text):
            return form
    return None


def extract_symptom(text: str) -> str | None:
    """Extract a small demo symptom vocabulary."""
    for pattern, symptom in _SYMPTOM_PATTERNS:
        if pattern.search(text):
            return symptom
    return None
