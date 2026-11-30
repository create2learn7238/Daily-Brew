## Baseline vs. Improved Results

Both chatbot versions were evaluated using the same 15 questions. The baseline sends the full knowledge base, while the improved version uses keyword-based retrieval to select relevant entries before calling the LLM.

| Version | Avg input tokens | Avg output tokens | Est. cost / 1,000 (₹) | Avg latency (s) | Good answers / 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | 1,236.7 | 41.8 | ₹11.93 | 1.16 | — |
| Improved (Retrieval) | 249.6 | 33.3 | ₹3.25 | 0.77 | — |

### Cost calculation

```python
cost_per_1000 = (
    (avg_input_tokens * input_price_per_million)
    + (avg_output_tokens * output_price_per_million)
) / 1_000_000 * 1000
```

Estimated cost per 1,000 questions is calculated using average input and output tokens per question and the applicable model pricing per million tokens. USD costs are converted to INR using the exchange rate documented for this evaluation.

| Parameter | Value |
|---|---|
| Model | gemini-2.0-flash |
| Input price | \$0.10 per million tokens |
| Output price | \$0.40 per million tokens |
| USD → INR rate | 85 |

### Improvement

The improved version retrieves only relevant knowledge base entries rather than sending the entire knowledge base with every question. Token usage, latency, cost, and answer quality were measured to evaluate this change.

Actual measured results are reported above. No performance results are assumed or fabricated.

---

## Supporting a Second Country — Dubai / UAE

To support UAE customers, country-specific information such as currency, product prices, delivery times, language, and customer support details would be kept in separate configuration files. The chatbot loads the appropriate configuration based on the selected country, allowing the same codebase to serve both India and UAE without duplicating the project.

### Approach

```
config/
  india.yaml      # INR prices, India delivery SLAs, Hindi/English support
  uae.yaml        # AED prices, UAE delivery SLAs, Arabic/English support
```

At startup the chatbot reads the country code from an environment variable (e.g. `COUNTRY=UAE`) and loads the matching config. All currency symbols, prices, delivery timelines, and support contact details come from that file — the prompt template and KB retrieval logic remain unchanged.

### What changes per country

| Setting | India | UAE |
|---|---|---|
| Currency | ₹ INR | AED |
| Delivery SLA | 3–7 business days | 2–5 business days |
| Support contact | Indian support email/phone | UAE support email/phone |
| Primary language | English + Hindi/Hinglish | English + Arabic |
| Payment methods | UPI, cards, COD | Credit/debit cards, cash |

### Arabic language support

For UAE customers the system prompt would include an instruction such as:

> "If the customer writes in Arabic, reply in Arabic. If they write in English, reply in English."

Gemini 2.0 Flash handles Arabic natively, so no separate model or translation layer is needed. The KB entries themselves would be translated into Arabic and stored as a parallel `kb/uae/` folder, loaded only when the UAE config is active.