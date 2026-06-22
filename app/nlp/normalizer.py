from __future__ import annotations

import re
import unicodedata


_ARABIC_DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_ASR_VARIANT_REPLACEMENTS = {
    "brejus": "bghit",
    "brejous": "bghit",
    "brejus": "bghit",
    "brijus": "bghit",
    "brigit": "bghit",
    "boata": "boite",
    "bouata": "boite",
    "bwata": "boite",
    "boitah": "boite",
    "dolyprane": "doliprane",
    "dolybrane": "doliprane",
    "dolibrane": "doliprane",
    "amoksisilin": "amoxicilline",
    "amoksicilin": "amoxicilline",
    "glucofaj": "glucophage",
    "omebrazol": "omeprazole",
    "claritin": "claritine",
    "toplexyl": "toplexil",
    "voltarene": "voltarene",
    "ultralevur": "ultra levure",
    "zitromax": "zithromax",
}
_PUNCTUATION_TO_SPACE = str.maketrans(
    {
        "?": " ",
        "!": " ",
        ",": " ",
        ";": " ",
        ":": " ",
        "،": " ",
        "؟": " ",
        ".": " ",
        "(": " ",
        ")": " ",
        "[": " ",
        "]": " ",
        "{": " ",
        "}": " ",
        '"': " ",
        "'": " ",
    }
)


def normalize_text(text: str) -> str:
    """
    Normalize user text while preserving Arabic, French, Darija, digits, and dosage separators.

    The function intentionally keeps units such as "250mg/5ml" readable for the dosage
    extractor, while making fuzzy medicine matching more stable.
    """
    value = unicodedata.normalize("NFKC", text)
    value = _ARABIC_DIACRITICS.sub("", value)
    value = (
        value.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ٱ", "ا")
        .replace("ؤ", "و")
        .replace("ئ", "ي")
        .replace("ة", "ه")
        .replace("ى", "ي")
        .replace("ـ", "")
        .replace("ڭ", "ك")
        .replace("گ", "ك")
        .replace("ڤ", "ف")
        .replace("پ", "ب")
        .replace("چ", "ش")
    )
    value = value.lower()
    value = value.translate(_PUNCTUATION_TO_SPACE)
    for variant, canonical in _ASR_VARIANT_REPLACEMENTS.items():
        value = re.sub(rf"\b{re.escape(variant)}\b", canonical, value)
    value = re.sub(r"\s+", " ", value).strip()
    return value
