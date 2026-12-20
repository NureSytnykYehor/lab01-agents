"""Експеримент ЛР 1: запити A-F на one-shot, manual-agent і adk-agent."""

import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUAL_DIR = ROOT / "manual-agent"
ADK_DIR = ROOT / "adk-agent"
PROBE = Path(__file__).resolve().parent / "adk_probe.py"
OUT = Path(__file__).resolve().parent / "results.json"

QUERIES = [
    ("A", "Один об'єкт",
     "Розкажи про аудіоформат Opus і як у ньому зберігаються теги."),
    ("B", "Порівняння двох об'єктів",
     "Порівняй FLAC і MP3 за типом стиснення та стандартом метаданих."),
    ("C", "Порівняння трьох об'єктів",
     "Чим відрізняються FLAC, ALAC і WAV?"),
    ("D", "Відсутній об'єкт",
     "Опиши аудіоформат DSD (Direct Stream Digital) і його стандарт "
     "метаданих."),
    ("E", "Загальне питання",
     "Що таке аудіокодек із втратами та без втрат загалом?"),
    ("F", "Дві дії (п. 17)",
     "Які формати без втрат (lossless) є в довіднику та чим "
     "відрізняються FLAC і ALAC?"),
]


def run(cmd: list[str], cwd: Path) -> tuple[str, float]:
    started = time.perf_counter()
    env = {**os.environ, "PYTHONPATH": str(cwd)}
    done = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True,
        check=True,
    )
    return done.stdout, round(time.perf_counter() - started, 2)


def main() -> None:
    results = []
    for qid, qtype, query in QUERIES:
        out, one_s = run(
            ["uv", "run", "python", "main.py", query, "--mode", "oneshot"],
            MANUAL_DIR,
        )
        one_answer = out.split("\n[one-shot]")[0].strip()

        trace_file = f"exp_{qid}.json"
        _, man_s = run(
            ["uv", "run", "python", "main.py", query,
             "--trace-name", trace_file],
            MANUAL_DIR,
        )
        trace = json.loads(
            (MANUAL_DIR / "traces" / trace_file).read_text("utf-8")
        )

        out, _ = run(
            ["uv", "run", "python", str(PROBE), query], ADK_DIR
        )
        adk = json.loads(out.strip().splitlines()[-1])

        results.append({
            "id": qid,
            "type": qtype,
            "query": query,
            "oneshot": {
                "seconds": one_s, "llm_calls": 1, "actions": 0,
                "answer": one_answer,
            },
            "manual": {
                "seconds": man_s,
                "steps": trace["steps"],
                "llm_calls": trace["llm_calls"],
                "actions": trace["action_calls"],
                "stop_reason": trace["stop_reason"],
                "trace_file": trace_file,
                "trace": trace["trace"],
                "answer": trace["final_answer"],
            },
            "adk": adk,
        })
        print(
            f"[{qid}] one-shot {one_s} s | manual {man_s} s, "
            f"llm={trace['llm_calls']}, act={trace['action_calls']} | "
            f"adk {adk['seconds']} s, llm={adk['llm_calls']}, "
            f"act={len(adk['tool_calls'])}",
            flush=True,
        )

    OUT.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), "utf-8"
    )


if __name__ == "__main__":
    main()
