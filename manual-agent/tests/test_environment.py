"""Модульні тести детермінованого середовища аудіоформатів."""

from agent.environment import (
    AUDIO_FORMATS,
    NOT_FOUND,
    list_audio_formats,
    list_formats_by_compression,
    lookup_audio_format,
)


def test_environment_has_at_least_five_formats():
    assert len(AUDIO_FORMATS) >= 5
    assert "flac" in list_audio_formats()


def test_lookup_existing_format():
    result = lookup_audio_format("flac")
    assert result.startswith("flac:")
    assert "Vorbis Comments" in result


def test_lookup_name_is_normalized():
    assert lookup_audio_format("  Ogg_Vorbis  ").startswith("ogg-vorbis:")
    assert lookup_audio_format("Ogg Vorbis").startswith("ogg-vorbis:")
    assert lookup_audio_format("FLAC").startswith("flac:")


def test_lookup_unknown_format_returns_not_found():
    result = lookup_audio_format("dsd")
    assert result.startswith(NOT_FOUND)
    assert "dsd" in result


def test_list_formats_by_compression_lossless_and_lossy():
    lossless = list_formats_by_compression("lossless")
    assert lossless.startswith("lossless formats")
    assert "flac" in lossless and "alac" in lossless and "wav" in lossless

    lossy = list_formats_by_compression("з втратами")
    assert lossy.startswith("lossy formats")
    assert "mp3" in lossy and "opus" in lossy


def test_list_formats_by_compression_unknown_category():
    assert list_formats_by_compression("quantum").startswith(NOT_FOUND)
