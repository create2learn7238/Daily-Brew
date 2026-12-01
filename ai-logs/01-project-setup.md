# 01 — Project Setup

> **Status:** Reconstructed development summary. The initial workspace creation and early configuration files were created outside the recorded AI chat transcript (`01-ai-session.md`).

## What Was Built
- **Project root:** `x:\LJ IET\Daily-Brew`
- **Directory structure:**
  - `kb/` — Knowledge base text entries (`kb001.txt`–`kb020.txt`)
  - `eval/` — Evaluation questions, expected answer rubric, and review sheet
  - `ai-logs/` — Organized Markdown development summaries (this folder)
  - `data/` and `Ai logs/` — Present as empty folders in the workspace
- **Configuration & project rules:**
  - `.gitignore` — Excludes `.env` from version control
  - `.env` — Local secret storage (excluded from Git; contents omitted for security)
  - `.env.example` — Template file containing only a placeholder (`Gemini_API_key="Your_key"`)
  - `AGENTS.md` — AI coding guidelines, project rules, API/key safety rules, and testing constraints
  - `README.md` — Results comparison and multi-country design documentation
  - `AI_Notes.md` — Log of AI mistakes caught, corrections made, and engineering decisions
  - `app.py` — Present as an empty file

## Approach and Decisions
- **Beginner-friendly simplicity:** Avoid complex abstractions and keep scripts standalone and easy to read (`AGENTS.md`).
- **Key safety:** Store the Gemini API key in `.env`, ignore `.env` via `.gitignore`, and document only a placeholder key name in `.env.example`.
- **Fair evaluation separation:** Keep `baseline.py` and `improved.py` in separate files, and restrict edits to `baseline.py` unless explicitly requested.
- **Cost control:** Avoid running Gemini API calls unless explicitly asked.

## Testing Performed
- Verified `.gitignore` ignores `.env` and `.env.example` uses a placeholder value only.
- No Python application code or API calls were executed as part of setup documentation.
