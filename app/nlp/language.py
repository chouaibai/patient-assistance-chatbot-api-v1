from __future__ import annotations

import re


_ARABIC_RE = re.compile(r"[\u0600-\u06ff]")

_DARIJA_LATIN_MARKERS = {
    "bghit",
    "baghi",
    "wach",
    "kayn",
    "kayna",
    "dyal",
    "dial",
    "lkou7a",
    "kou7a",
    "skhana",
    "s5ana",
    "kanbghi",
    "kanqlb",
    "bghina",
    "dawa",
    "qras",
    "9ras",
    "7bat",
    "ch7al",
}

_FRENCH_MARKERS = {
    "je",
    "veux",
    "cherche",
    "avez",
    "vous",
    "disponible",
    "boite",
    "boites",
    "comprime",
    "comprimes",
    "sirop",
    "pour",
    "toux",
    "besoin",
    "cherche",
    "voulez",
    "syrup",
}


def detect_language(text: str) -> str:
    """Detect a coarse language label useful for the demo."""
    has_arabic = bool(_ARABIC_RE.search(text))
    latin_tokens = set(re.findall(r"[a-z0-9]+", text))
    has_latin_letters = bool(re.search(r"[a-z]", text))
    has_darija_latin = bool(latin_tokens & _DARIJA_LATIN_MARKERS)
    has_french = bool(latin_tokens & _FRENCH_MARKERS)

    if has_arabic:
        if has_latin_letters:
            return "arabic_or_darija_mixed"
        return "arabic_or_darija"
    if has_darija_latin:
        return "darija_french_mixed"
    if has_french:
        return "french"
    if latin_tokens:
        return "unknown_latin"
    return "unknown"
