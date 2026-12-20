"""Оркестрація: цикл Observe -> Reason -> Validate -> Act -> Update -> Evaluate."""

import time
from collections.abc import Callable

from .environment import list_formats_by_compression, lookup_audio_format
from .errors import DecisionError
from .reasoning import get_decision
from .state import AgentState
from .validator import validate_decision

MAX_STEPS = 6
MAX_LLM_CALLS = 8

DecideFn = Callable[[str, list[str], int, int], dict]

ACTION_HANDLERS: dict[str, Callable[[dict[str, str]], str]] = {
    "lookup_audio_format": lambda args: lookup_audio_format(args["name"]),
    "list_formats_by_compression": lambda args: list_formats_by_compression(
        args["compression"]
    ),
}


def execute_action(decision: dict, state: AgentState) -> str | None:
    """Dispatcher: перетворює перевірене рішення на виклик Python-функції."""
    action = decision["action"]
    args = decision["arguments"]
    if action == "finish":
        state.final_answer = args["answer"]
        state.finished = True
        state.stop_reason = "finish"
        return None
    handler = ACTION_HANDLERS.get(action)
    if handler is None:
        raise DecisionError(f"no handler for action {action!r}")
    state.action_calls += 1
    return handler(args)


def print_step(record: dict) -> None:
    """Друкує стислий журнал одного кроку циклу в термінал."""
    print(f"\nSTEP {record['step']}")
    print(f"  ACTION:      {record['action']} {record['arguments'] or ''}")
    if record.get("decision_summary"):
        print(f"  DECISION:    {record['decision_summary']}")
    if record["observation"] is not None:
        print(f"  OBSERVATION: {record['observation']}")


def run_agent(
    goal: str,
    decide: DecideFn = get_decision,
    max_steps: int = MAX_STEPS,
    max_llm_calls: int = MAX_LLM_CALLS,
    verbose: bool = True,
) -> AgentState:
    """Виконує повний цикл агента до досягнення мети або вичерпання бюджету."""
    state = AgentState(goal=goal)

    while not state.finished:
        if state.llm_calls >= max_llm_calls:
            state.finished = True
            state.stop_reason = "max_llm_calls"
            state.final_answer = (
                f"Агент зупинився: вичерпано ліміт викликів LLM ({max_llm_calls}) "
                "без фінальної відповіді."
            )
            break

        if state.step >= max_steps:
            state.finished = True
            state.stop_reason = "max_steps"
            state.final_answer = (
                f"Агент зупинився: вичерпано ліміт кроків ({max_steps}) "
                "без фінальної відповіді."
            )
            break

        state.step += 1
        record: dict = {"step": state.step}
        decision: dict | None = None
        started = time.perf_counter()

        try:
            state.llm_calls += 1
            decision = decide(state.goal, state.observations, state.step, max_steps)
            validate_decision(decision)
            observation = execute_action(decision, state)
            record.update(
                action=decision["action"],
                arguments=decision["arguments"],
                decision_summary=decision.get("decision_summary", ""),
            )
        except DecisionError as exc:
            observation = f"ERROR: {exc}"
            record.update(
                action="rejected",
                arguments=None,
                decision_summary="",
                rejected=decision,
            )

        record["observation"] = observation
        record["seconds"] = round(time.perf_counter() - started, 2)
        state.trace.append(record)
        if observation is not None:
            state.observations.append(observation)
        if verbose:
            print_step(record)

    return state
