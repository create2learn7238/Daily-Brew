# 05 — Gemini API Integration

> **Status:** Summary based on `baseline.py`, `improved.py`, `.env.example`, and Turn 2 of `01-ai-session.md`.

## What Was Built
- Implemented `call_llm(system, user)` in `baseline.py` (and reused the same implementation in `improved.py`) using:
  - `python-dotenv` (`load_dotenv()`) to load environment variables from `.env`
  - `google-genai` (`from google import genai` and `from google.genai import types`)
- Configured module-level client and model:
  - `_client = genai.Client(api_key=os.environ["Gemini_API_key"])`
  - `_MODEL = "gemini-2.0-flash"`

## Approach and Decisions
- **System instructions:** Passed the `system` prompt via `types.GenerateContentConfig(system_instruction=system)` rather than concatenating it into the user message.
- **Exact token usage:** Returned `(response.text, usage.prompt_token_count, usage.candidates_token_count)` directly from `response.usage_metadata` so token counts reflect actual API billing metadata.
- **Environment variable naming & security:** Used `os.environ["Gemini_API_key"]` to match `.env.example` (`Gemini_API_key="Your_key"`), keeping secrets out of source code and logs.
- **Gemini 2.0 Flash pricing documented in `README.md`:** \$0.10 per million input tokens and \$0.40 per million output tokens (converted at ₹85 / USD for cost estimation).

## Testing Performed
- No API calls were executed inside the AI assistant session.
- The user ran `baseline.py` and `improved.py` externally, confirming `call_llm()` returned valid answers and `usage_metadata` token counts for all 15 questions in `results_baseline.json` and `results_improved.json`.
