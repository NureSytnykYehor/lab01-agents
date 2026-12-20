"""Запускає ADK-агента на одному запиті й друкує JSON з подіями."""

import json
import sys
import time

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv(".env")

from app.agent import root_agent  # noqa: E402


def main() -> None:
    query = sys.argv[1]
    started = time.perf_counter()
    service = InMemorySessionService()
    session = service.create_session_sync(user_id="exp", app_name="app")
    runner = Runner(
        agent=root_agent, session_service=service, app_name="app"
    )
    message = types.Content(
        role="user", parts=[types.Part.from_text(text=query)]
    )
    events = list(
        runner.run(
            new_message=message, user_id="exp", session_id=session.id
        )
    )
    seconds = round(time.perf_counter() - started, 2)
    tool_calls, tool_responses, texts = [], [], []
    llm_calls = 0
    for event in events:
        if not event.content or not event.content.parts:
            continue
        parts = event.content.parts
        if event.author == root_agent.name and any(
            p.function_call or p.text for p in parts
        ):
            llm_calls += 1
        for part in parts:
            if part.function_call:
                tool_calls.append(
                    {
                        "name": part.function_call.name,
                        "args": dict(part.function_call.args or {}),
                    }
                )
            if part.function_response:
                tool_responses.append(
                    {
                        "name": part.function_response.name,
                        "response": part.function_response.response,
                    }
                )
            if part.text and event.author == root_agent.name:
                texts.append(part.text)
    print(
        json.dumps(
            {
                "seconds": seconds,
                "llm_calls": llm_calls,
                "tool_calls": tool_calls,
                "tool_responses": tool_responses,
                "final_answer": "\n".join(texts).strip(),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
