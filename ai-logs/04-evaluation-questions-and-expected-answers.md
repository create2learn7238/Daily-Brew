# 04 — Evaluation Questions and Expected Answers

> **Status:** Summary based on `eval/questions.txt`, `eval/expected.md`, `eval/improved_review.md`, and `01-ai-session.md`.

## What Was Built
- **`eval/questions.txt`:** 15 customer support questions (one per line) used to evaluate both `baseline.py` and `improved.py`.
- **`eval/expected.md`:** Scoring rubric mapping each of the 15 questions to the key facts or behaviors a good answer must contain.
- **`eval/improved_review.md`:** Manual evaluation sheet containing Question `#`, `Question`, `Expected key points` (copied from `expected.md`), blank `Actual answer`, and blank `GOOD / BAD` columns, plus a summary count table.

## Approach and Decisions
- **Targeted edge cases:** Beyond standard product questions (storage, home brewing, caffeine, allergens, wholesale, damaged items, discount codes, unopened storage), the evaluation set intentionally includes tricky scenarios:
  - **Medical safety guardrails:** Q4 (pregnancy) and Q5 (heart condition)
  - **Off-topic rejection:** Q6 ("Who won the IPL this year?")
  - **Angry customer de-escalation:** Q7 (delayed order demanding an immediate refund)
  - **Hinglish comprehension:** Q8 ("Cold brew kitne din chalega agar maine bottle khol di?") and Q9 ("Mujhe hazelnut flavour chahiye — kya yeh available hai?")
  - **KB gap / honest refusal:** Q15 ("Do you offer oat milk or plant-based lattes?")
- **Human-in-the-loop quality scoring:** Answer quality (`GOOD / BAD`) is intentionally left blank in `eval/improved_review.md` and marked as `—` in `README.md` so the human reviewer evaluates quality without AI-invented scores.

## Testing Performed
- Verified `eval/questions.txt` contains 15 non-empty questions and was consumed by both `baseline.py` and `improved.py` to generate 15-entry result files (`results_baseline.json` and `results_improved.json`).
