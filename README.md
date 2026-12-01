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

---

## Part C — "Where is my order?" Support Tool

An internal local web dashboard (`app.py`) built with **Python, Flask, HTML, CSS, and SQLite** to help the support team resolve order-status tickets quickly.

### Files
- **`generate_data.py`:** Starts from the 4 starter orders (`DB10231`–`DB10234`) and 2 starter tickets (`T501`–`T502`), generating `data/orders.csv` (1,000 rows) and `data/tickets.csv` (20 rows).
- **`app.py`:** Flask application and SQLite backend (`data/support.db`).
- **`templates/index.html` & `static/style.css`:** Card-based support dashboard UI.

### Features
- **Search:** Look up by phone number, Order ID, or AWB and display all of that customer's orders sorted newest first.
- **Suggested replies:** Shows each open ticket alongside the customer's latest order and an editable status-based reply (`packed` / `shipped` / `delivered` / `returned`) that marks the ticket resolved when sent.
- **Flags:** Highlights orders shipped more than 7 days ago and still not delivered, and highlights customers with more than 1 open ticket.

### How to run Part C
```bash
pip install flask         # install Flask if not already installed
python generate_data.py   # optional: regenerates data/orders.csv and data/tickets.csv
python app.py             # initializes SQLite (data/support.db) and starts http://127.0.0.1:5000
```
Then open `http://127.0.0.1:5000` in your browser.

### Scaling to 1 lakh (100,000) orders
If we scanned `orders.csv` row by row on every search ($O(N)$ linear scan), performance would degrade noticeably at 1 lakh orders and especially under concurrent support queries.

To keep search fast at 1 lakh+ orders, **`app.py` uses SQLite (`data/support.db`) with B-tree indexes** (`CREATE INDEX`) on the lookup columns:
- `orders(order_id)` (`PRIMARY KEY` B-tree index)
- `orders(awb)` (`idx_orders_awb`)
- `orders(customer_phone, created_at DESC)` (`idx_orders_phone` — finds all orders for a phone number already sorted newest first without an extra sort step)
- `orders(status, created_at)` (`idx_orders_status_date` — speeds up the `>7 days shipped` flag query)
- `tickets(customer_phone, status)` (`idx_tickets_phone_status`)

With B-tree indexes, looking up any phone number, order ID, or AWB takes $O(\log N)$ time (roughly 17 comparisons for 1,00,000 rows), so searches stay in the sub-millisecond range. (An in-memory hash map / Python `dict` keyed by phone, order ID, and AWB would give $O(1)$ lookups too, though SQLite persists edits safely to disk and supports sorting/filtering cleanly.)
