"""Тести циклу агента без звернень до API: рішення моделі підміняє сценарій (п. 10)."""

from agent.loop import run_agent


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        return next(queue)

    return decide


def test_lookup_then_finish():
    decide = scripted(
        [
            {
                "action": "lookup_audio_format",
                "arguments": {"name": "opus"},
                "decision_summary": "Потрібні перевірені дані про Opus.",
            },
            {
                "action": "finish",
                "arguments": {"answer": "Opus — відкритий lossy-кодек (RFC 6716)."},
                "decision_summary": "Спостереження достатньо для відповіді.",
            },
        ]
    )
    state = run_agent("Що таке Opus?", decide=decide, verbose=False)
    assert state.stop_reason == "finish"
    assert state.step == 2
    assert state.action_calls == 1
    assert state.llm_calls == 2
    assert state.observations[0].startswith("opus:")


def test_two_actions_trajectory():
    decide = scripted(
        [
            {
                "action": "list_formats_by_compression",
                "arguments": {"compression": "lossless"},
                "decision_summary": "Спершу визначимо перелік lossless-форматів.",
            },
            {
                "action": "lookup_audio_format",
                "arguments": {"name": "flac"},
                "decision_summary": "Потрібні деталі про FLAC.",
            },
            {
                "action": "finish",
                "arguments": {"answer": "Серед lossless-форматів є FLAC, ALAC і WAV."},
                "decision_summary": "Обидві дії виконано.",
            },
        ]
    )
    state = run_agent("Які є lossless-формати та що таке FLAC?", decide=decide, verbose=False)
    assert state.stop_reason == "finish"
    assert state.action_calls == 2
    assert state.llm_calls == 3
    assert state.observations[0].startswith("lossless formats")
    assert state.observations[1].startswith("flac:")


def test_stops_at_max_steps():
    def endless(goal, observations, step, max_steps):
        return {"action": "lookup_audio_format", "arguments": {"name": "flac"}}

    state = run_agent("Зациклитися", decide=endless, max_steps=3, max_llm_calls=10, verbose=False)
    assert state.stop_reason == "max_steps"
    assert state.step == 3
    assert state.llm_calls == 3
    assert state.finished is True


def test_stops_at_max_llm_calls():
    def endless(goal, observations, step, max_steps):
        return {"action": "lookup_audio_format", "arguments": {"name": "mp3"}}

    state = run_agent("Бюджет LLM", decide=endless, max_steps=6, max_llm_calls=2, verbose=False)
    assert state.stop_reason == "max_llm_calls"
    assert state.llm_calls == 2
    assert state.step == 2
    assert state.finished is True


def test_invalid_action_becomes_observation_and_recovers():
    decide = scripted(
        [
            {"action": "rm_rf", "arguments": {}},
            {"action": "finish", "arguments": {"answer": "Виправлено після помилки."}},
        ]
    )
    state = run_agent("Тест відхилення дії", decide=decide, verbose=False)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.trace[0]["action"] == "rejected"
    assert state.stop_reason == "finish"
    assert state.action_calls == 0
    assert state.llm_calls == 2
