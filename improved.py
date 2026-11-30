# improved.py: BM25-based retrieval — sends only the top-3 KB entries.
#
# Differences from baseline.py:
#   - load_kb()     →  load_kb_entries()  parses each file as a separate doc
#   - retrieve()    scores every doc with BM25 and returns the top-k texts
#   - SYSTEM_PROMPT stays identical; only the {kb} payload shrinks
#   - call_llm()    is identical to baseline.py (Gemini, usage_metadata)

import glob
import os
import time
import json
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

# ── optional: install with  pip install rank-bm25
from rank_bm25 import BM25Okapi

# ── Gemini client (same as baseline) ────────────────────────────────────────
load_dotenv()
_client = genai.Client(api_key=os.environ["Gemini_API_key"])
_MODEL = "gemini-3.5-flash-lite" 
TOP_K = 3  # number of KB entries to retrieve


# ── KB loading ───────────────────────────────────────────────────────────────
def load_kb_entries():
    """Return a list of raw text strings, one per KB file."""
    entries = []
    for path in sorted(glob.glob("kb/*.txt")):
        entries.append(open(path, encoding="utf-8").read().strip())
    return entries


# ── BM25 retrieval ───────────────────────────────────────────────────────────
def tokenize(text: str) -> list[str]:
    """Lowercase and split on non-alphanumeric characters."""
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(query: str, entries: list[str], top_k: int = TOP_K) -> str:
    """Score every KB entry with BM25 and return the top-k joined as text."""
    corpus = [tokenize(e) for e in entries]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(tokenize(query))

    # pick top_k indices by descending score
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    top_entries = [entries[i] for i in ranked[:top_k]]
    return "\n\n".join(top_entries)


# ── Prompt ───────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.

Answer ONLY using the knowledge base below. If the answer is not in it,
say you are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""


# ── LLM call (identical to baseline) ────────────────────────────────────────
def call_llm(system: str, user: str) -> tuple[str, int, int]:
    """Calls Gemini and returns (answer_text, input_tokens, output_tokens)."""
    response = _client.models.generate_content(
        model=_MODEL,
        contents=user,
        config=types.GenerateContentConfig(
            system_instruction=system,
        ),
    )
    usage = response.usage_metadata
    return (
        response.text,
        usage.prompt_token_count,
        usage.candidates_token_count,
    )


# ── Main answer function ─────────────────────────────────────────────────────
def answer(question: str, entries: list[str]) -> dict:
    start = time.time()
    kb_snippet = retrieve(question, entries)

    text, tok_in, tok_out = call_llm(
        SYSTEM_PROMPT.format(kb=kb_snippet), question
    )

    return {
        "question": question,
        "answer": text,
        "retrieved_entries": kb_snippet,   # handy for debugging retrieval
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.time() - start, 2),
    }


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    entries = load_kb_entries()

    questions = [
        q.strip()
        for q in open("eval/questions.txt", encoding="utf-8")
        if q.strip()
    ]

    results = [answer(q, entries) for q in questions]

    json.dump(
        results,
        open("results_improved.json", "w"),
        indent=2,
        ensure_ascii=False,
    )

    print(f"done: {len(results)} questions  |  top_k={TOP_K}")
