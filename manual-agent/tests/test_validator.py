"""Модульні тести валідатора рішень і розбору JSON."""

import pytest

from agent.errors import DecisionError
from agent.reasoning import parse_decision
from agent.validator import validate_decision


@pytest.mark.parametrize(
    "decision",
    [
        {"action": "lookup_audio_format", "arguments": {"name": "flac"}},
        {"action": "list_formats_by_compression", "arguments": {"compression": "lossless"}},
        {"action": "finish", "arguments": {"answer": "Готова відповідь."}},
    ],
)
def test_valid_decisions(decision):
    validate_decision(decision)


@pytest.mark.parametrize(
    "decision",
    [
        {"action": "delete_files", "arguments": {}},
        {"action": "lookup_audio_format", "arguments": {}},
        {"action": "lookup_audio_format", "arguments": {"name": 42}},
        {"action": "lookup_audio_format", "arguments": {"name": "   "}},
        {"action": "lookup_audio_format", "arguments": {"name": "flac", "extra": "x"}},
        {"action": "list_formats_by_compression", "arguments": {"name": "lossless"}},
        {"action": "finish"},
        {"action": "finish", "arguments": "text"},
    ],
)
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


@pytest.mark.parametrize("raw", [None, "", "не json", '["list", "not", "object"]'])
def test_parse_decision_rejects_invalid_json(raw):
    with pytest.raises(DecisionError):
        parse_decision(raw)
