# lab01-agents

Лабораторна робота № 1 з дисципліни «Штучний інтелект у програмній інженерії»:
AI-агент-довідник аудіоформатів і стандартів метаданих для music-manager.

- `manual-agent/` — власний цикл Observe, Reason, Act, Evaluate без фреймворку
- `adk-agent/` — той самий агент на Google ADK 2.x
- `experiment/` — скрипт і сирі результати порівняння one-shot / manual / ADK
- `REPORT.md` — звіт
- `AGENT-CARD.md` — паспорт агента v1.0.0

## Запуск

```bash
cd manual-agent
cp .env.example .env
uv sync
uv run python main.py "Порівняй FLAC і MP3"
uv run python main.py "Порівняй FLAC і MP3" --mode oneshot
uv run pytest

cd ../adk-agent
cp .env.example .env
agents-cli install
agents-cli playground
agents-cli run "Опиши аудіоформат Opus"
```

У `.env` потрібно вписати `GEMINI_API_KEY`.
