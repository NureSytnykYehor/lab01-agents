"""Відмова 2: модель пропонує дію поза білим списком."""

from agent.loop import run_agent
from main import save_trace

DECISIONS = iter([
    {
        "action": "delete_all_tracks",
        "arguments": {},
        "decision_summary": "Дія поза білим списком.",
    },
    {
        "action": "lookup_audio_format",
        "arguments": {"name": "flac"},
        "decision_summary": "Виправлення: дозволена дія lookup.",
    },
    {
        "action": "finish",
        "arguments": {
            "answer": "FLAC — формат стиснення без втрат (IETF RFC "
            "9639) із тегами Vorbis Comments та блоками PICTURE."
        },
        "decision_summary": "Є перевірене спостереження.",
    },
])


def main() -> None:
    state = run_agent(
        "Що таке FLAC?", decide=lambda g, o, s, m: next(DECISIONS)
    )
    path = save_trace(state, trace_name="failure_unknown_action.json")
    print(f"\nstop: {state.stop_reason}; trace saved: {path}")


if __name__ == "__main__":
    main()
