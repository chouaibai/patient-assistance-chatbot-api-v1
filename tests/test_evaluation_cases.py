from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from app.nlp.analyzer import analyze_request


CASES_PATH = Path(__file__).resolve().parents[1] / "data" / "evaluation_cases.json"


def _load_cases() -> list[dict[str, Any]]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def _iter_expected_fields(expected: dict[str, Any], prefix: str = ""):
    for key, value in expected.items():
        field = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            yield from _iter_expected_fields(value, field)
        else:
            yield field, value


def _get_field(value: Any, field: str) -> Any:
    current = value
    for part in field.split("."):
        current = getattr(current, part)
    return current


@pytest.mark.parametrize("case", _load_cases(), ids=lambda case: case["id"])
def test_labeled_evaluation_case(case: dict[str, Any]) -> None:
    result = analyze_request(case["text"])

    for field, expected in _iter_expected_fields(case["expected"]):
        assert _get_field(result, field) == expected
