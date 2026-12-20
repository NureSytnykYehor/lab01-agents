"""Інтерфейс командного рядка для мінімального агента та базової лінії (ЛР 1)."""

import argparse
import json
import time
from pathlib import Path

from agent.loop import MAX_LLM_CALLS, MAX_STEPS, run_agent
from agent.state import AgentState
from baseline import one_shot_answer


def save_trace(state: AgentState, trace_name: str | None = None) -> Path:
    """Зберігає повне трасування запуску агента у JSON-файл."""
    Path("traces").mkdir(exist_ok=True)
    filename = trace_name or f"trace_{time.strftime('%Y%m%d_%H%M%S')}.json"
    path = Path("traces") / filename
    payload = {
        "goal": state.goal,
        "stop_reason": state.stop_reason,
        "steps": state.step,
        "action_calls": state.action_calls,
        "llm_calls": state.llm_calls,
        "final_answer": state.final_answer,
        "trace": state.trace,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Мінімальний AI-агент: довідник аудіоформатів music-manager (ЛР 1)"
    )
    parser.add_argument("goal", help="мета агента в лапках")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS)
    parser.add_argument("--max-llm-calls", type=int, default=MAX_LLM_CALLS)
    parser.add_argument("--trace-name", default=None, help="ім'я файлу у traces/")
    args = parser.parse_args()

    started = time.perf_counter()
    if args.mode == "oneshot":
        print(one_shot_answer(args.goal))
        print(f"\n[one-shot] LLM calls: 1, time: {time.perf_counter() - started:.2f} s")
        return

    state = run_agent(
        args.goal,
        max_steps=args.max_steps,
        max_llm_calls=args.max_llm_calls,
    )
    elapsed = time.perf_counter() - started
    print("\nFINAL ANSWER:\n" + (state.final_answer or ""))
    print(
        f"\n[agent] steps: {state.step}, actions: {state.action_calls}, "
        f"LLM calls: {state.llm_calls}, stop: {state.stop_reason}, time: {elapsed:.2f} s"
    )
    print(f"trace saved: {save_trace(state, trace_name=args.trace_name)}")


if __name__ == "__main__":
    main()
