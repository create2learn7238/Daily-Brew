# 06 — Retrieval Improvement

> **Status:** Summary based on `improved.py`, `AI_Notes.md`, `01-ai-session.md`, and `results_improved.json`. (Note: an empty `improve.py` existed in the workspace; the retrieval chatbot was created in `improved.py`.)

## What Was Built
- **`improved.py`:** A retrieval-augmented version of the chatbot that sends only the top 3 KB entries (`TOP_K = 3`) instead of all 20 entries.
  - `load_kb_entries()` loads each `kb/*.txt` file as a separate string in a list.
  - `tokenize(text)` lowercases text and extracts alphanumeric tokens with `re.findall(r"[a-z0-9]+", text.lower())`.
  - `retrieve(query, entries, top_k=3)` builds a `BM25Okapi` index (`rank-bm25` v0.2.2) over the tokenized KB entries, scores them against the tokenized query, and joins the top 3 entries with `\n\n`.
  - `answer(question, entries)` uses the exact same `SYSTEM_PROMPT` and `call_llm()` as `baseline.py`, records `retrieved_entries` for debugging, and writes `results_improved.json`.

## Approach and Decisions
- **Controlled variable change:** Kept `SYSTEM_PROMPT`, `_MODEL` (`gemini-2.0-flash`), and `call_llm()` identical to `baseline.py` so token and latency changes isolate the effect of retrieval.
- **Known retrieval weaknesses identified (without altering code):**
  - **No stemming/lemmatization:** Word forms like `pregnant` vs. `pregnancy` or `fridge` vs. `refrigerated` do not match as tokens.
  - **No synonym handling:** Queries like `"shipment"` do not match `"order"`.
  - **Fragile single-keyword queries & Hinglish gaps:** Generic words (e.g., `"order"`) or Hinglish tokens absent from English KB text can cause wrong entries to outrank the target entry (for example, in `results_improved.json`, Q8 Hinglish *"Cold brew kitne din chalega agar maine bottle khol di?"* retrieved `kb-005`, `kb-013`, `kb-007` instead of `kb-001`, causing the model to reply *"I am not sure about that"*; and Q12 *"My order arrived with a cracked bottle..."* retrieved `kb-008`, `kb-016`, `kb-005` instead of `kb-006`).
  - **Rebuilding index per query:** `BM25Okapi(corpus)` runs inside `retrieve()`, which is fast for 20 entries but would need caching at larger scale.
- **Anti-overfitting decision (`AI_Notes.md`):** After discovering retrieval misses, the developer intentionally kept `improved.py` and the KB unchanged rather than tuning them to the test set, ensuring an honest evaluation.

## Testing Performed
- Verified `rank-bm25` (v0.2.2) was installed in the Python environment.
- The user ran `improved.py` externally on `eval/questions.txt`, producing `results_improved.json` (15 questions).
- Offline retrieval behavior was tested independently using `test_retrieval.py` (see `07-testing-and-comparison.md`).
