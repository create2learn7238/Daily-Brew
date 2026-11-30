# test_retrieval.py
# Tests the BM25 retrieval function in improved.py without making any API calls.
#
# Note: the actual function names in improved.py are:
#   load_kb_entries()  (not load_kb)
#   retrieve()         (not retrieve_kb)
# We import those directly below.

import re

# --- Import only the retrieval functions from improved.py ---
# Importing improved.py will also create the Gemini client object (module-level
# code), but it will NOT make any API call. No tokens are spent.
from improved import load_kb_entries, retrieve

# ------------------------------------------------------------------
# Questions to test
# ------------------------------------------------------------------
QUESTIONS = [
    "How do I make cold brew coffee at home?",
    "How long can I keep cold brew in the fridge?",
    "How much caffeine is in a 200ml cold brew?",
    "Where is my order?",
    "I am pregnant, can I drink cold brew?",
    "How do I store coffee beans?",
]

# ------------------------------------------------------------------
# Helper: pull the KB ID from an entry string (e.g. "- id: kb-002")
# ------------------------------------------------------------------
def get_kb_id(entry_text: str) -> str:
    match = re.search(r"id:\s*(kb-\d+)", entry_text)
    return match.group(1) if match else "unknown"


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
def main():
    # Load all KB entries from the kb/ folder (no API calls)
    entries = load_kb_entries()
    print(f"Loaded {len(entries)} KB entries\n")
    print("=" * 60)

    for i, question in enumerate(QUESTIONS, start=1):
        # Retrieve the top-3 entries using BM25 (no API calls)
        snippet = retrieve(question, entries, top_k=3)

        # Split the joined snippet back into individual entries
        retrieved = [e.strip() for e in snippet.split("\n\n") if e.strip()]

        print(f"\nQ{i}: {question}")
        print(f"     Retrieved {len(retrieved)} entries:")

        for rank, entry in enumerate(retrieved, start=1):
            kb_id = get_kb_id(entry)
            # Print the ID and the first line of the entry as a preview
            first_line = entry.splitlines()[0] if entry else ""
            print(f"       [{rank}] {kb_id}  —  {first_line}")

        print("-" * 60)


if __name__ == "__main__":
    main()
