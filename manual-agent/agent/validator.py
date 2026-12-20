"""Guardrail: модель пропонує, програма перевіряє рішення до виконання."""

from .errors import DecisionError

ALLOWED_ACTIONS: dict[str, set[str]] = {
    "lookup_audio_format": {"name"},
    "list_formats_by_compression": {"compression"},
    "finish": {"answer"},
}


def validate_decision(decision: dict) -> None:
    """Перевіряє, що рішення моделі належить білому списку та має коректні аргументи."""
    action = decision.get("action")
    if action not in ALLOWED_ACTIONS:
        raise DecisionError(f"unknown action: {action!r}")

    arguments = decision.get("arguments")
    if not isinstance(arguments, dict):
        raise DecisionError("arguments must be a JSON object")

    required = ALLOWED_ACTIONS[action]
    missing = required - arguments.keys()
    if missing:
        raise DecisionError(f"missing arguments for {action}: {sorted(missing)}")

    extra = arguments.keys() - required
    if extra:
        raise DecisionError(f"unexpected arguments for {action}: {sorted(extra)}")

    for key in required:
        value = arguments[key]
        if not isinstance(value, str) or not value.strip():
            raise DecisionError(f"argument {key!r} must be a non-empty string")
