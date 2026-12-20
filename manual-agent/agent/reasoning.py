"""Компонент прийняття рішень: LLM як політика policy(state) -> action."""

import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from .errors import DecisionError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
RETRY_ATTEMPTS = 5
RETRY_BASE_DELAY_S = 3.0

AGENT_INSTRUCTION = """
You are the decision component of a small educational AI agent specializing in audio formats and metadata standards for the music-manager project.
You do not chat. On every call you choose exactly one action.

Available actions:
1. lookup_audio_format
   Use it when verified information about a specific audio format is needed.
   Arguments: {"name": string}
   e.g. "flac", "mp3", "opus", "aac", "wav", "ogg-vorbis", "alac"
2. list_formats_by_compression
   Use it when the user asks which lossless or lossy audio formats are supported in the environment, or asks to list/filter formats by compression type before comparing them.
   Arguments: {"compression": string}
   e.g. "lossless" or "lossy"
3. finish
   Use it when the verified observations are enough to reach the goal,
   or when the environment reported that the information does not exist,
   or when the question is a general conceptual question that does not require looking up a specific format.
   Arguments: {"answer": string}
   final answer in Ukrainian (unless the user explicitly asked in another language).

Return valid JSON only:
{
  "action": "lookup_audio_format | list_formats_by_compression | finish",
  "arguments": {...},
  "decision_summary": "one short sentence: why this action"
}

Rules:
- Before answering about a specific audio format, call lookup_audio_format for each mentioned format separately.
- Use ONLY facts from VERIFIED OBSERVATIONS in the final answer about specific formats.
- If an observation starts with NOT_FOUND, explicitly state that there is no verified data in the environment; do not invent or supplement facts from general knowledge.
- If an observation starts with ERROR, fix your previous decision.
- Do not repeat a lookup or list call that is already present in VERIFIED OBSERVATIONS.
- For general conceptual questions (e.g. what lossless vs lossy audio compression is in general), call finish directly without tool lookups.
- decision_summary must be one short sentence; do not reveal hidden chain-of-thought.
""".strip()

_client: genai.Client | None = None


def get_client() -> genai.Client:
    """Лінива ініціалізація: тести без мережі імпортують модуль без ключа."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def call_with_retry(fn):
    """Повторює виклик API при тимчасових помилках 429/503 з експоненційною паузою."""
    last_exc: Exception | None = None
    for attempt in range(RETRY_ATTEMPTS):
        try:
            return fn()
        except genai_errors.APIError as exc:
            last_exc = exc
            if exc.code in (429, 500, 503) and attempt + 1 < RETRY_ATTEMPTS:
                time.sleep(RETRY_BASE_DELAY_S * (2**attempt))
                continue
            raise
    raise last_exc  # pragma: no cover


def build_observation(goal: str, observations: list[str], step: int, max_steps: int) -> str:
    """OBSERVE: формує те, що бачить модель на поточному кроці."""
    known = "\n".join(f"- {item}" for item in observations) or "None yet."
    return (
        f"GOAL:\n{goal}\n\n"
        f"CURRENT STEP: {step} of {max_steps}\n\n"
        f"VERIFIED OBSERVATIONS:\n{known}\n\n"
        "AVAILABLE ACTIONS: lookup_audio_format, list_formats_by_compression, finish\n"
        "Choose the next action."
    )


def parse_decision(text: str | None) -> dict:
    """Перетворює текст відповіді моделі на словник або піднімає DecisionError."""
    try:
        decision = json.loads(text)  # type: ignore[arg-type]
    except (json.JSONDecodeError, TypeError) as exc:
        raise DecisionError(f"invalid JSON from model: {exc}") from exc
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")
    return decision


def get_decision(goal: str, observations: list[str], step: int, max_steps: int) -> dict:
    """REASON: один виклик LLM повертає одне структуроване рішення."""
    prompt = build_observation(goal, observations, step, max_steps)
    response = call_with_retry(
        lambda: get_client().models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=AGENT_INSTRUCTION,
                response_mime_type="application/json",
            ),
        )
    )
    return parse_decision(response.text)
