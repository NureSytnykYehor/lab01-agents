"""Середовище агента: перевірені відомості про аудіоформати та метадані для music-manager.

Детермінований код без звернень до LLM.
Джерела фактів:
- FLAC: IETF RFC 9639 "Free Lossless Audio Codec (FLAC)" (2024), Xiph.org FLAC Format.
- MP3: ISO/IEC 11172-3 (MPEG-1 Audio Layer III, 1993), ID3v2.3 / ID3v2.4 Informal Standards (id3.org).
- Opus: IETF RFC 6716 "Definition of the Opus Audio Codec" (2012), RFC 7845 "Ogg Encapsulation for Opus" (2016).
- AAC: ISO/IEC 13818-7 (MPEG-2 AAC, 1997), ISO/IEC 14496-3 / 14496-12 (MP4 / ISO Base Media File Format).
- WAV: Microsoft & IBM "Multimedia Programming Interface and Data Specifications 1.0" (RIFF WAVE, 1991).
- Ogg Vorbis: Xiph.org Vorbis I Specification (2000), IETF RFC 3533 "The Ogg Encapsulation Format" (2003).
- ALAC: Apple Lossless Audio Codec Open Source Specification (Apache 2.0, 2011), ISO/IEC 14496-12 (M4A).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class AudioFormatSpec:
    """Перевірена специфікація одного аудіоформату."""

    compression: str
    tag_standard: str
    description: str


AUDIO_FORMATS: dict[str, AudioFormatSpec] = {
    "flac": AudioFormatSpec(
        compression="lossless",
        tag_standard="Vorbis Comments + блок PICTURE",
        description=(
            "FLAC (IETF RFC 9639, Xiph.org): відкритий аудіоформат стиснення без втрат "
            "(lossless), що зменшує розмір PCM-потоку приблизно вдвічі без втрати точності. "
            "Метадані зберігаються у власних блоках FLAC: текстові теги у форматі Vorbis Comments "
            "(UTF-8) та обкладинки в блоках PICTURE."
        ),
    ),
    "mp3": AudioFormatSpec(
        compression="lossy",
        tag_standard="ID3v1 / ID3v2 (ID3v2.3, ID3v2.4)",
        description=(
            "MP3 (ISO/IEC 11172-3, MPEG-1 Audio Layer III): формат стиснення з втратами "
            "(lossy) на основі психоакустичної моделі, який забезпечує майже універсальну "
            "сумісність із програвачами. Метадані зберігаються переважно в заголовках ID3v2 "
            "(ID3v2.3/ID3v2.4) із підтримкою UTF-8/UTF-16 та вбудованих обкладинок APIC."
        ),
    ),
    "opus": AudioFormatSpec(
        compression="lossy",
        tag_standard="Vorbis Comments (OpusTags, RFC 7845)",
        description=(
            "Opus (IETF RFC 6716 / RFC 7845): відкритий безпатентний кодек стиснення з втратами "
            "(lossy), який поєднує технології SILK і CELT та забезпечує високу якість на низьких "
            "бітрейтах і мінімальну алгоритмічну затримку. У контейнері Ogg теги зберігаються "
            "у заголовку OpusTags за синтаксисом Vorbis Comments."
        ),
    ),
    "aac": AudioFormatSpec(
        compression="lossy",
        tag_standard="MP4 / iTunes atoms (ilst)",
        description=(
            "AAC (ISO/IEC 13818-7, ISO/IEC 14496-3): формат стиснення з втратами (lossy), "
            "розроблений як наступник MP3 із вищою ефективністю кодування на однакових бітрейтах. "
            "У контейнері MP4/M4A метадані та обкладинки зберігаються в ієрархічних атомах "
            "MP4/iTunes (блок udta/meta/ilst)."
        ),
    ),
    "wav": AudioFormatSpec(
        compression="lossless",
        tag_standard="RIFF INFO chunks (опційно ID3v2)",
        description=(
            "WAV (Microsoft/IBM RIFF WAVE, 1991): контейнерний формат, який зазвичай містить "
            "нестиснутий лінійний PCM-аудіопотік без втрат (lossless) із великим обсягом файлів. "
            "Стандартні метадані обмежені блоками RIFF INFO (часто без повної підтримки Unicode), "
            "тому на практиці додатково використовують вбудований блок ID3v2."
        ),
    ),
    "ogg-vorbis": AudioFormatSpec(
        compression="lossy",
        tag_standard="Vorbis Comments",
        description=(
            "Ogg Vorbis (Xiph.org Vorbis I, контейнер Ogg RFC 3533): відкритий безпатентний "
            "формат стиснення з втратами (lossy), створений як вільна альтернатива MP3. "
            "Метадані зберігаються у вигляді пар ключ-значення Vorbis Comments у кодуванні UTF-8 "
            "з підтримкою довільної кількості полів."
        ),
    ),
    "alac": AudioFormatSpec(
        compression="lossless",
        tag_standard="MP4 / iTunes atoms (ilst)",
        description=(
            "ALAC (Apple Lossless Audio Codec, відкритий під ліцензією Apache 2.0 у 2011): "
            "формат стиснення аудіо без втрат (lossless) у контейнері MP4/M4A з нативною "
            "підтримкою в екосистемі Apple. Метадані та обкладинки зберігаються в атомах "
            "MP4/iTunes (ilst), аналогічно до AAC у M4A."
        ),
    ),
}

NOT_FOUND = "NOT_FOUND"

COMPRESSION_ALIASES: dict[str, str] = {
    "lossless": "lossless",
    "без-втрат": "lossless",
    "lossy": "lossy",
    "з-втратами": "lossy",
}


def normalize_name(name: str) -> str:
    """Зводить 'Ogg Vorbis', 'ogg_vorbis', ' FLAC ' до канонічного ключа."""
    cleaned = name.strip().lower().replace(" ", "-").replace("_", "-")
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    if cleaned == "vorbis":
        return "ogg-vorbis"
    return cleaned


def lookup_audio_format(name: str) -> str:
    """Return verified technical information about one audio format and its tag standard.

    Use it when the user asks about a specific audio format such as
    flac, mp3, opus, aac, wav, ogg-vorbis or alac.

    Args:
        name: Identifier of the audio format, e.g. "flac", "mp3", "ogg-vorbis".

    Returns:
        A string "<id>: <verified description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    spec = AUDIO_FORMATS.get(key)
    if spec is None:
        return f"{NOT_FOUND}: no verified information about audio format '{name}'."
    return f"{key}: {spec.description}"


def list_formats_by_compression(compression: str) -> str:
    """List verified audio formats in the environment by compression category.

    Use it when the user asks which lossless or lossy formats are available in the
    knowledge environment, or wants to filter formats by compression type before
    looking up specific formats.

    Args:
        compression: Compression category, either "lossless" or "lossy".

    Returns:
        A line listing matching format identifiers and their tag standards,
        or a line starting with NOT_FOUND for an unknown category.
    """
    norm = COMPRESSION_ALIASES.get(normalize_name(compression))
    if norm is None:
        return (
            f"{NOT_FOUND}: unknown compression category '{compression}'. "
            "Supported categories: lossless, lossy."
        )
    matches = [
        f"{fmt_id} ({spec.tag_standard})"
        for fmt_id, spec in sorted(AUDIO_FORMATS.items())
        if spec.compression == norm
    ]
    return f"{norm} formats ({len(matches)}): " + "; ".join(matches) + "."


def list_audio_formats() -> str:
    """Return identifiers of all audio formats known to the environment."""
    return ", ".join(sorted(AUDIO_FORMATS))
