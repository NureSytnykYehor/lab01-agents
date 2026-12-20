"""Модульні тести інструментів та конфігурації ADK-агента без викликів API."""

from app.agent import INSTRUCTION, root_agent
from app.environment import NOT_FOUND, list_formats_by_compression, lookup_audio_format


def test_lookup_audio_format_known():
    res = lookup_audio_format("FLAC")
    assert res.startswith("flac:")
    assert "RFC 9639" in res


def test_lookup_audio_format_unknown():
    assert lookup_audio_format("dsd").startswith(NOT_FOUND)


def test_list_formats_by_compression():
    lossless = list_formats_by_compression("lossless")
    assert "flac" in lossless and "alac" in lossless and "wav" in lossless


def test_agent_instruction_and_tools():
    for section in (
        "ROLE:",
        "PURPOSE:",
        "LANGUAGE:",
        "BEHAVIOR RULES:",
        "LIMITATIONS:",
    ):
        assert section in INSTRUCTION
    assert len(root_agent.tools) == 2
