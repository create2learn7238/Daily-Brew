# 02 — Knowledge Base Creation

> **Status:** Partially reconstructed development summary. `kb001.txt`–`kb005.txt` were created before the recorded AI chat (`01-ai-session.md`); `kb006.txt`–`kb020.txt` were created during Turn 1 of `01-ai-session.md`.

## What Was Built
- **20 plain-text knowledge base files** in `kb/`:
  - **Original 5 entries (`kb001.txt`–`kb005.txt`):**
    - `kb-001` (`storage`): Cold brew refrigeration (2–6°C, finish within 7 days after opening) and bean storage (airtight container, away from sunlight, 4 weeks)
    - `kb-002` (`brewing`): Home cold brew recipe (1 part coarse-ground coffee, 8 parts cold water, steep 12–16 hours, strain)
    - `kb-003` (`health-safety`): Products are food, not medicine; advise consulting a doctor for pregnancy, heart conditions, or medication; never give medical advice
    - `kb-004` (`orders`): Shipping in 1–2 business days, delivery in 3–7 business days by pin code, ask for order number and hand over to support
    - `kb-005` (`caffeine`): ~150 mg caffeine per 200 ml cold brew bottle; ~60 mg per cup of instant coffee
  - **Added 15 entries (`kb006.txt`–`kb020.txt`):**
    - `kb-006` (`returns`), `kb-007` (`ingredients`), `kb-008` (`allergens`), `kb-009` (`subscription`), `kb-010` (`packaging`), `kb-011` (`flavours`), `kb-012` (`wholesale`), `kb-013` (`expiry`), `kb-014` (`payment`), `kb-015` (`discount-codes`), `kb-016` (`missing-order`), `kb-017` (`brewing-equipment`), `kb-018` (`gifting`), `kb-019` (`account`), `kb-020` (`taste-profile`)

## Approach and Decisions
- **Uniform structured text format:** Every file follows the exact three-field layout (`- id:`, `topic:`, `text:`) established in `kb001.txt`–`kb005.txt`.
- **One entry per file:** Storing each topic in its own `.txt` file lets `baseline.py` concatenate all files easily while allowing `improved.py` to treat each file as a distinct document for retrieval.
- **Safety and support boundaries:** Included explicit guardrails in `kb-003` (no medical advice) and handoff instructions in order/return entries (`kb-004`, `kb-006`, `kb-016`).

## Testing Performed
- Existing files `kb001.txt`–`kb005.txt` were read before generating `kb006.txt`–`kb020.txt` to ensure identical formatting.
- Running `test_retrieval.py` later confirmed `load_kb_entries()` loads all 20 KB entries cleanly.
