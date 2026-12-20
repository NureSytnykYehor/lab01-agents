# manual-agent

Мінімальний агент без фреймворку. Модулі пакета `agent/`:

- `environment.py` — середовище й детерміновані дії
- `state.py` — `AgentState`
- `reasoning.py` — спостереження, інструкція, виклик Gemini
- `validator.py` — білий список дій і перевірка аргументів
- `loop.py` — диспетчер і цикл агента
- `errors.py` — `DecisionError`

`baseline.py` — one-shot базова лінія, `main.py` — CLI,
`failure_demo.py` — демонстрація відхилення невідомої дії.
