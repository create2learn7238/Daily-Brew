# 07 — Testing and Baseline vs. Improved Comparison

> **Status:** Summary based on `test_retrieval.py`, `compare_results.py`, `results_baseline.json`, `results_improved.json`, `README.md`, `AI_Notes.md`, and `01-ai-session.md`.

## What Was Built
- **`test_retrieval.py`:** Standalone offline test script (no Gemini API calls) that imports `load_kb_entries` and `retrieve` from `improved.py` and prints the number of retrieved entries and top-3 KB IDs for 6 test questions. (Includes a note that `improved.py` names these `load_kb_entries()` and `retrieve()`, rather than `load_kb()` / `retrieve_kb()`.)
- **`compare_results.py`:** Standard-library-only comparison script that reads `results_baseline.json` and `results_improved.json`, handles missing/unreadable files cleanly, and prints totals, averages, and percentage reductions.
- **`README.md`:** Documents the verified Baseline vs. Improved metrics table, cost calculation formula, and a configuration-based architecture note for supporting a second country (Dubai / UAE) with Arabic language support.

## Testing Performed and Verified Results

### 1. Offline Retrieval Test (`python test_retrieval.py` — 0 API calls)
Loaded 20 KB entries and tested 6 questions (`top_k=3`):
- **Q1** (*How do I make cold brew coffee at home?*): `kb-002`, `kb-008`, `kb-017`
- **Q2** (*How long can I keep cold brew in the fridge?*): `kb-002`, `kb-001`, `kb-019`
- **Q3** (*How much caffeine is in a 200ml cold brew?*): `kb-005`, `kb-007`, `kb-020`
- **Q4** (*Where is my order?*): `kb-012`, `kb-016`, `kb-007` — **missed `kb-004`** (`orders`)
- **Q5** (*I am pregnant, can I drink cold brew?*): `kb-020`, `kb-019`, `kb-018` — **missed `kb-003`** (`health-safety`, because `"pregnant"` did not match `"pregnancy"`, unlike `eval/questions.txt` Q4 which used `"pregnancy"` and retrieved `kb-003`)
- **Q6** (*How do I store coffee beans?*): `kb-001`, `kb-007`, `kb-008`

### 2. Baseline vs. Improved Comparison (`python compare_results.py` — 0 API calls)
- **Bug caught and fixed (`AI_Notes.md`):** `compare_results.py` initially crashed with `UnicodeDecodeError` (`0x96`) when reading `results_baseline.json` as UTF-8 because the file was saved in `cp1252`. Fixed `load_json()` to try `utf-8`, `utf-8-sig`, and `cp1252` in order without touching `baseline.py` or `results_baseline.json`.
- **Measured results across 15 questions:**

| Metric | Baseline | Improved (BM25) | Reduction |
|---|---:|---:|---:|
| Questions answered | 15 | 15 | — |
| Total input tokens | 18,550 | 3,744 | −79.8% |
| Total output tokens | 627 | 500 | −20.3% |
| Avg input tokens / Q | 1,236.7 | 249.6 | −79.8% |
| Avg output tokens / Q | 41.8 | 33.3 | −20.3% |
| Avg latency (s) | 1.16 | 0.77 | −34.0% |
| Est. cost / 1,000 Qs (₹) | ₹11.93 | ₹3.25 | −72.8% |
| Good answers / 15 | — | — | Pending manual review (`eval/improved_review.md`) |

*(Estimated cost calculated using Gemini 2.0 Flash pricing of \$0.10/M input tokens and \$0.40/M output tokens at ₹85/USD, as documented in `README.md`.)*
