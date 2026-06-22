from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from rapidfuzz import fuzz, process

from app.nlp.normalizer import normalize_text


DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "medicines.json"
MATCH_THRESHOLD = 78
_TOKEN_RE = re.compile(r"[0-9A-Za-zÀ-ÿ\u0600-\u06ff]+")
_COMMON_NON_MEDICINE_TOKENS = {
    "a",
    "avez",
    "besoin",
    "bghit",
    "boite",
    "boites",
    "ch7al",
    "cherche",
    "cold",
    "comprime",
    "comprimes",
    "cough",
    "cream",
    "creme",
    "crème",
    "de",
    "des",
    "deux",
    "dial",
    "disponible",
    "douleur",
    "dyal",
    "est",
    "fever",
    "fievre",
    "fièvre",
    "je",
    "kayn",
    "kayna",
    "la",
    "le",
    "les",
    "lkou7a",
    "mal",
    "pain",
    "pour",
    "qras",
    "rhume",
    "sachet",
    "sachets",
    "sirop",
    "skhana",
    "spray",
    "syrup",
    "toux",
    "trois",
    "un",
    "une",
    "veux",
    "vous",
    "wach",
    "شراب",
    "علب",
    "علبة",
    "علبتين",
    "كاين",
    "كحة",
    "للصخانة",
    "للسخانة",
    "دواء",
    "دوا",
    "هل",
}


@dataclass(frozen=True)
class MedicineMatch:
    id: str
    canonical_name: str
    score: float
    matched_alias: str


@lru_cache(maxsize=1)
def load_medicines() -> list[dict]:
    """Load demo medicines from JSON once per process."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def _alias_index() -> dict[str, dict]:
    index: dict[str, dict] = {}
    for medicine in load_medicines():
        names = [medicine["canonical_name"], *medicine.get("aliases", [])]
        for name in names:
            index[normalize_text(name)] = medicine
    return index


def _candidate_phrases(text: str, *, max_words: int) -> list[str]:
    tokens = _TOKEN_RE.findall(text)
    candidates: list[str] = []
    seen: set[str] = set()

    for size in range(min(max_words, len(tokens)), 0, -1):
        for start in range(0, len(tokens) - size + 1):
            phrase = " ".join(tokens[start : start + size])
            compact = phrase.replace(" ", "")
            if phrase in seen:
                continue
            if size == 1 and (
                phrase in _COMMON_NON_MEDICINE_TOKENS
                or phrase.isdigit()
                or len(compact) < 4
            ):
                continue
            if not any(
                token not in _COMMON_NON_MEDICINE_TOKENS and not token.isdigit()
                for token in phrase.split()
            ):
                continue
            seen.add(phrase)
            candidates.append(phrase)

    return candidates


def extract_medicine(text: str) -> MedicineMatch | None:
    """Find the best medicine match using exact containment first, then fuzzy spans."""
    normalized_text = normalize_text(text)
    index = _alias_index()

    best_exact_alias = ""
    best_exact_medicine: dict | None = None
    for alias, medicine in index.items():
        if alias and alias in normalized_text and len(alias) > len(best_exact_alias):
            best_exact_alias = alias
            best_exact_medicine = medicine

    if best_exact_medicine:
        return MedicineMatch(
            id=best_exact_medicine["id"],
            canonical_name=best_exact_medicine["canonical_name"],
            score=1.0,
            matched_alias=best_exact_alias,
        )

    choices = list(index.keys())
    fuzzy_choices = [alias for alias in choices if len(alias.replace(" ", "")) >= 4]
    max_alias_words = max((len(alias.split()) for alias in fuzzy_choices), default=1)
    best_fuzzy_match: tuple[str, float, int] | None = None

    for candidate in _candidate_phrases(normalized_text, max_words=max_alias_words):
        fuzzy_match = process.extractOne(
            candidate,
            fuzzy_choices,
            scorer=fuzz.WRatio,
            score_cutoff=MATCH_THRESHOLD,
        )
        if not fuzzy_match:
            continue
        alias, score, choice_index = fuzzy_match
        if best_fuzzy_match is None:
            best_fuzzy_match = (alias, score, choice_index)
            continue
        best_alias, best_score, _ = best_fuzzy_match
        if score > best_score or (score == best_score and len(alias) > len(best_alias)):
            best_fuzzy_match = (alias, score, choice_index)

    if not best_fuzzy_match:
        return None

    alias, score, _ = best_fuzzy_match
    medicine = index[alias]
    return MedicineMatch(
        id=medicine["id"],
        canonical_name=medicine["canonical_name"],
        score=score / 100,
        matched_alias=alias,
    )
