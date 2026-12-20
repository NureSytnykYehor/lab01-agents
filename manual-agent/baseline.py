"""Базова лінія: один виклик LLM без циклу, дій і середовища."""

from agent.reasoning import MODEL, call_with_retry, get_client


def one_shot_answer(goal: str) -> str:
    """Повертає відповідь за один виклик моделі без звернення до середовища."""
    response = call_with_retry(
        lambda: get_client().models.generate_content(model=MODEL, contents=goal)
    )
    return response.text or ""
