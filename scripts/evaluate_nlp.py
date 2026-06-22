from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.nlp.analyzer import analyze_request


DEFAULT_CASES_PATH = PROJECT_ROOT / "data" / "evaluation_cases.json"


@dataclass
class FieldFailure:
    case_id: str
    text: str
    field: str
    expected: Any
    actual: Any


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
        if isinstance(current, dict):
            current = current.get(part)
        else:
            current = getattr(current, part)
    return current


def _format_percent(correct: int, total: int) -> str:
    if total == 0:
        return "n/a"
    return f"{(correct / total) * 100:.1f}%"


def evaluate(cases_path: Path) -> tuple[int, int, dict[str, list[bool]], list[FieldFailure]]:
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    field_results: dict[str, list[bool]] = defaultdict(list)
    failures: list[FieldFailure] = []
    exact_matches = 0

    for case in cases:
        result = analyze_request(case["text"])
        case_ok = True

        for field, expected in _iter_expected_fields(case["expected"]):
            actual = _get_field(result, field)
            ok = actual == expected
            field_results[field].append(ok)
            if not ok:
                case_ok = False
                failures.append(
                    FieldFailure(
                        case_id=case["id"],
                        text=case["text"],
                        field=field,
                        expected=expected,
                        actual=actual,
                    )
                )

        if case_ok:
            exact_matches += 1

    return exact_matches, len(cases), field_results, failures


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate NLP extraction accuracy against labeled examples."
    )
    parser.add_argument(
        "cases_path",
        nargs="?",
        type=Path,
        default=DEFAULT_CASES_PATH,
        help="Path to a JSON file of evaluation cases.",
    )
    parser.add_argument(
        "--min-case-accuracy",
        type=float,
        default=0.0,
        help="Fail if exact case accuracy is below this value, from 0.0 to 1.0.",
    )
    args = parser.parse_args()

    exact_matches, total_cases, field_results, failures = evaluate(args.cases_path)
    case_accuracy = exact_matches / total_cases if total_cases else 0.0

    print(f"Evaluation file: {args.cases_path}")
    print(
        f"Exact case accuracy: {exact_matches}/{total_cases} "
        f"({_format_percent(exact_matches, total_cases)})"
    )
    print()
    print("Field accuracy:")
    for field in sorted(field_results):
        values = field_results[field]
        correct = sum(values)
        total = len(values)
        print(f"  {field}: {correct}/{total} ({_format_percent(correct, total)})")

    if failures:
        print()
        print("Failures:")
        for failure in failures:
            print(f"  [{failure.case_id}] {failure.field}")
            print(f"    text: {failure.text}")
            print(f"    expected: {failure.expected!r}")
            print(f"    actual:   {failure.actual!r}")

    if case_accuracy < args.min_case_accuracy:
        print()
        print(
            "Case accuracy is below the configured threshold: "
            f"{case_accuracy:.3f} < {args.min_case_accuracy:.3f}"
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
