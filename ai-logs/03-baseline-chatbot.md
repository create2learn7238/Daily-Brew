# 03 — Baseline Chatbot

> **Status:** Partially reconstructed development summary. The initial `baseline.py` skeleton and its live execution (`results_baseline.json`) occurred outside the recorded AI chat; the `call_llm` integration was added in Turn 2 of `01-ai-session.md`.

## What Was Built
- **`baseline.py`:** A naive full-context customer support chatbot ("Brew Buddy") for Daily Brew.
  - `load_kb()` reads and concatenates every file matching `kb/*` in sorted order.
  - `SYSTEM_PROMPT` instructs the model to answer only from the injected knowledge base, admit when it is unsure and offer support team handoff, and never give medical advice.
  - `answer(question)` formats `SYSTEM_PROMPT` with the entire KB, calls `call_llm()`, measures wall-clock latency (`latency_s`), and returns a result dictionary.
  - `__main__` reads non-empty lines from `eval/questions.txt`, runs `answer(q)` for each, and writes `results_baseline.json`.

## Approach and Decisions
- **Naive baseline design:** Sending the full 20-entry KB on every request establishes an accuracy and cost/latency reference point before adding retrieval.
- **Immutability for fair comparison:** Once completed, `baseline.py` was locked against further edits (`AGENTS.md`) so baseline vs. improved comparisons remain fair. (Even when `results_baseline.json` was later found to be saved in `cp1252` encoding, the fix was placed in `compare_results.py` rather than modifying `baseline.py`, as recorded in `AI_Notes.md`.)

## Testing Performed
- The user ran `baseline.py` externally against all 15 questions in `eval/questions.txt`, generating `results_baseline.json`.
- Verified metrics from `results_baseline.json` (via `compare_results.py`):
  - **Questions answered:** 15
  - **Total input tokens:** 18,550 (avg **1,236.7** / question)
  - **Total output tokens:** 627 (avg **41.8** / question)
  - **Average latency:** **1.16 s**
