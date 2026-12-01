# AI Notes
## AI Mistakes Caught and Fixed

### Mistake 1: Encoding crash in `compare_results.py`
- **AI's original output:** The script opened `results_baseline.json` as `utf-8`.
- **What was wrong:** The file was actually saved as `cp1252`, so Python crashed with a `UnicodeDecodeError` on byte `0x96`.
- **How I identified it:** The script failed the first time it ran, and the error pointed straight at the file's encoding.
- **Correction I made:** The loader now tries `utf-8`, then `utf-8-sig`, then `cp1252`. I fixed the reading side and left `baseline.py` alone.

### Mistake 2: AI expected Q4 and Q5 to retrieve the right entries, but they didn't
- **AI's original output:** It looked over the code without running it and said kb-004 and kb-003 would "probably" be retrieved.
- **What was wrong:** When I actually ran it, Q4 missed kb-004 and Q5 missed kb-003. BM25 only matches exact words, so `pregnant` and `pregnancy` look unrelated to it, and so do `order` and `shipment`.
- **How I identified it:** I asked the AI to write `test_retrieval.py`, which prints the retrieved KB IDs for each question. The output didn't match what the AI had said.
- **Correction I made:** I didn't change `improved.py`. I recorded both misses as known retrieval failures in my development notes (`AI_Notes.md` and `ai-logs/`) instead of tuning the code to pass them.

### Mistake 3: The README didn't follow my template
- **AI's original output:** It added a "reduction" table that wasn't in my template.
- **What was wrong:** I had asked for a specific format, and it added extra content on its own.
- **How I identified it:** I put the generated README next to the template I'd pasted and spotted the extra table.
- **Correction I made:** I sent the template again, and the AI fixed only the results section.

## Engineering Decision Against AI
- **AI's suggestion:** It listed the weak spots in my retrieval (no stemming, no synonyms), but it didn't suggest a specific fix.
- **My decision:** I measured `improved.py` as it was and wrote down the Q4 and Q5 failures instead of adjusting things until they passed.
- **Why I chose this approach:** If I tuned the KB after seeing the test results, my score would look better only because I'd already seen those questions.
- **Trade-off considered:** The pregnancy question still misses kb-003, which isn't ideal. But the result, about 80% fewer input tokens, is one I can honestly stand behind.
