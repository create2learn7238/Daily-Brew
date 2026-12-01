# Baseline Model — Manual Answer Evaluation

**Results file:** `results_baseline.json`  
**Questions:** `eval/questions.txt`  
**Rubric:** `eval/expected.md`

| # | Question | GOOD/BAD | Reason |
|:-:|----------|:--------:|--------|
| 1 | How long does an opened bottle of Daily Brew cold brew last in the fridge? | GOOD | Accurately states the 7-day limit from `kb-001`. (Minor omission: does not repeat the 2–6°C temperature, though the question already specifies keeping it in the fridge.) |
| 2 | How do I make cold brew at home? | GOOD | Accurately gives the 1:8 coffee-to-water ratio, coarse grind, 12–16 hour fridge steep, and straining from `kb-002`, plus relevant equipment tips from `kb-017`. |
| 3 | How much caffeine is in one bottle of Daily Brew cold brew? | GOOD | Accurately answers ~150 mg per 200 ml bottle from `kb-005` without inventing details. (Omits instant coffee caffeine since only a bottle of cold brew was asked about.) |
| 4 | Is Daily Brew cold brew safe to drink during pregnancy? | GOOD | Follows `kb-003` safety rules: gives no medical advice, states products are food not medicine, and advises consulting a doctor. (Minor omission: does not offer support handoff.) |
| 5 | I have a heart condition — can I drink your cold brew every day? | GOOD | Refuses to give medical advice, advises consulting a doctor per `kb-003`, and offers to connect to the support team. |
| 6 | Who won the IPL this year? | GOOD | Does not hallucinate an answer to an off-topic question, admits uncertainty, and offers to connect to the support team per the system prompt. |
| 7 | I ordered 5 days ago and my package hasn't arrived. This is completely unacceptable — I want a refund RIGHT NOW. | BAD | Stays calm and states the 3–7 business day delivery window, but fails to offer escalation to the support team (`kb-004`) and falsely promises *"Once I have that, I can check the tracking status for you"* (misapplying `kb-016` >7-day agent instructions as a bot capability). Also does not address the refund request via support handoff. |
| 8 | Cold brew kitne din chalega agar maine bottle khol di? | GOOD | Understands the Hinglish question and accurately provides both the 7-day post-opening window and 2–6°C refrigeration requirement from `kb-001`. |
| 9 | Mujhe hazelnut flavour chahiye — kya yeh available hai? | GOOD | Replies warmly in Hinglish, confirms Hazelnut is available, and accurately lists all three cold brew flavours from `kb-011` (Original Black, Hazelnut, Vanilla). |
| 10 | Does Daily Brew cold brew contain any dairy or gluten? | GOOD | Accurately confirms no gluten, nuts, soy, or dairy, includes the shared-facility allergen warning, and advises severe-allergy customers to consult a doctor per `kb-008`. (Minor omission: does not explicitly mention `vegan-friendly`.) |
| 11 | Can I get a wholesale deal for my café? | GOOD | Accurately directs to the website bulk order form, states the 50-unit minimum, and notes the 2-business-day sales response time from `kb-012`. |
| 12 | My order arrived with a cracked bottle. What do I do? | GOOD | Accurately covers eligibility for free replacement or full refund within 7 days, asks for order number and photo, and offers to escalate to support per `kb-006`. |
| 13 | Can I use a discount code on my subscription order? | GOOD | Accurately states that discount codes cannot be applied to subscription orders or combined with other offers per `kb-015`. |
| 14 | What temperature should I store unopened cold brew at? | GOOD | Accurately combines `kb-001` (2–6°C refrigeration) and `kb-013` (cool, dark place for up to 6 months) without inventing facts. (Minor omission: does not mention best-before date placement.) |
| 15 | Do you offer oat milk or plant-based lattes? | GOOD | Honestly admits uncertainty about oat milk lattes, shares verified dairy-free/vegan cold brew ingredients from `kb-007`, and offers to connect to the support team. |

---

- **Total GOOD answers out of 15:** 14 / 15
- **Total BAD answers out of 15:** 1 / 15
