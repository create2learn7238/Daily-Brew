# Daily Brew — AI Customer Support & Internal Order Lookup

This repository contains two parts of the Daily Brew take-home assignment:
- **Part B:** **Brew Buddy**, a Gemini-powered customer support chatbot comparing a naive full-knowledge-base baseline (`baseline.py`) against a BM25 keyword-retrieval version (`improved.py`).
- **Part C:** An internal **"Where Is My Order?" Support Tool** (`app.py`) built with Flask and indexed SQLite to help support staff look up customer orders, spot delayed shipments/repeat tickets, and draft status-based replies.

---

## Part B — Brew Buddy Support Chatbot

### 1. Overview
- **Baseline (`baseline.py`):** Loads all 20 knowledge base files (`kb/kb001.txt`–`kb020.txt`) into the system prompt on every question and calls Gemini (`gemini-3.5-flash-lite`). Accurate, but sends ~1,237 input tokens per query.
- **Improved (`improved.py`):** Uses BM25 (`rank-bm25`) to score the 20 KB entries against the customer's question and sends only the **top 3** matching entries (`TOP_K = 3`), cutting input token usage by ~80%.
- Both scripts use the same system prompt, model, and Gemini `usage_metadata` token tracking so the comparison stays fair.

### 2. Prerequisites
- **Python:** 3.10 or higher (developed and tested on Python `3.13.7`)
- **pip** (Python package manager)
- **Git** (to clone the repository)
- A **Google Gemini API key** (for running `baseline.py` or `improved.py` live)

### 3. Installation & Setup
1. **Clone the repository:**
   ```powershell
   git clone https://github.com/create2learn7238/Daily-Brew.git
   cd Daily-Brew
   ```

2. **Create and activate a virtual environment:**

   On Windows (PowerShell):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   *(On Windows Command Prompt, run `venv\Scripts\activate.bat`. On macOS/Linux, run `source venv/bin/activate`.)*

3. **Install dependencies from `requirements.txt`:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Set up `.env` from `.env.example`:**
   ```powershell
   copy .env.example .env
   ```
   *(On macOS/Linux, use `cp .env.example .env`.)*

5. **Add your Gemini API key (keep secrets private):**
   Open `.env` and replace the placeholder with your real key:
   ```env
   Gemini_API_key="your-actual-gemini-api-key"
   ```
   - `.gitignore` excludes `.env` so your key is never committed to Git. Never hardcode or print keys in code.
   - **Model configuration:** The Gemini model name is configured directly in code (`_MODEL = "gemini-3.5-flash-lite"` in both `baseline.py` and `improved.py`), not in `.env`.

### 4. Running Part B
> **Note:** `baseline.py` and `improved.py` make live Gemini API calls (15 calls each). `test_retrieval.py` and `compare_results.py` run offline with zero API calls.

- **Run the baseline chatbot** (generates `results_baseline.json`):
  ```powershell
  python baseline.py
  ```
- **Run the improved BM25 chatbot** (generates `results_improved.json`):
  ```powershell
  python improved.py
  ```
- **Test retrieval offline on 6 sample questions** (no Gemini API calls; requires `Gemini_API_key` in `.env` at import time):
  ```powershell
  python test_retrieval.py
  ```
- **Compare baseline vs. improved metrics** (reads existing JSON result files, no API calls):
  ```powershell
  python compare_results.py
  ```

### 5. Where Results and Evaluation Files Are Stored
- `eval/questions.txt` — 15 test questions (including medical guardrails, off-topic, angry customer, Hinglish, and an unanswerable KB gap).
- `eval/expected.md` — Expected answer rubric for all 15 questions.
- `results_baseline.json` — Raw baseline answers, token counts, and latencies.
- `results_improved.json` — Raw improved answers, retrieved KB snippets, token counts, and latencies.
- `eval/baseline_review.md` — Manual quality evaluation of baseline answers (`14 / 15` GOOD).
- `eval/improved_review.md` — Manual quality evaluation of improved answers (`11 / 15` GOOD).

### 6. Baseline vs. Improved Results

Measured across the same 15 questions in `eval/questions.txt`:

| Version | Avg Input Tokens | Avg Output Tokens | Estimated Cost per 1,000 Questions (₹) | Avg Latency (s) | Good Answers / 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | 1,236.7 | 41.8 | ₹40.42 | 1.16 | 14 / 15 |
| Improved (Retrieval) | 249.6 | 33.3 | ₹13.45 | 0.77 | 11 / 15 |

**Key takeaway:** BM25 retrieval reduced average input tokens by **79.8%** (`18,550` → `3,744` total), output tokens by **20.3%** (`627` → `500` total), and latency by **34.0%** (`1.16s` → `0.77s`). However, because BM25 relies on exact keyword overlap, answer quality dropped from **14/15** to **11/15** (missing `kb-004` on Q7, Hinglish storage `kb-001` on Q8, `cracked` vs. `damaged` `kb-006` on Q12, and omitting `kb-013` unopened storage details on Q14).

### 7. Cost Estimation Formula & Assumptions

```python
cost_per_1000_usd = (
    (avg_input_tokens * input_price_per_million)
    + (avg_output_tokens * output_price_per_million)
) / 1_000_000 * 1000
cost_per_1000_inr = cost_per_1000_usd * usd_to_inr_rate
```

- **Model:** `gemini-3.5-flash-lite` (standard paid-tier rates: **$0.30** per 1M input tokens, **$2.50** per 1M output tokens)
- **Exchange rate used:** ₹85 per USD
- **Disclaimer:** These figures are **estimates** based on published paid-tier per-token rates and measured token averages. Actual billed cost varies with pricing updates, exchange rate changes, and account tier (for example, requests within the Gemini free tier incur ₹0).

### 8. Supporting a Second Country — Dubai / UAE (Bonus Design)
To expand to UAE customers without duplicating the codebase, country-specific settings (currency `AED`, UAE delivery SLAs, local support contacts, payment options, and language rules) can live in separate config files (e.g., `config/india.yaml` and `config/uae.yaml`) selected via an environment variable such as `COUNTRY=UAE`. Because Gemini handles Arabic natively, adding a parallel translated `kb/uae/` folder and instructing the prompt to reply in Arabic when the customer writes in Arabic requires no separate translation model.

### 9. What I'd Do Next With Another Week *(Future Work — Not Yet Implemented)*
- **Better retrieval:** Add word stemming/lemmatization, synonym/Hinglish keyword expansion (e.g., `cracked` ↔ `damaged`, `pregnant` ↔ `pregnancy`), or lightweight embeddings alongside BM25; prebuild the BM25 index once at startup; and handle `0.0`-score queries locally instead of passing 3 unrelated KB entries.
- **Automated evaluation:** Add an automated regression suite checking retrieval recall (confirming expected KB IDs appear in top-3) and an LLM-as-a-judge rubric scorer against `eval/expected.md`.
- **Caching:** Cache responses for frequent, identical/near-identical FAQs (e.g., caffeine content, home brewing ratio, shelf life) to cut repeat latency and API spend.
- **Logging & monitoring:** Log retrieval scores, fallback rates (`"I am not sure"`), and API latencies to quickly identify KB gaps.
- **Broader KB coverage & multi-turn chat:** Add entries for common gaps surfaced during testing (e.g., plant-based milk options, cancellation workflows) and support multi-turn conversation history.
- **Deployment:** Wrap the chatbot in a clean web API with input validation and rate limiting.

---

## Part C — "Where Is My Order?" Internal Support Tool

### 1. Overview
A lightweight internal web dashboard built with **Python, Flask, HTML, CSS, and SQLite** so support staff can quickly answer *"Where is my order?"* messages.

- `generate_data.py` — Generates `data/orders.csv` (1,000 rows) and `data/tickets.csv` (20 rows) starting from the assignment's 4 starter orders and 2 starter tickets.
- `app.py` — Flask server and SQLite database loader (`data/support.db`) with indexed lookups.
- `templates/index.html` & `static/style.css` — Card-based dashboard UI.

### 2. Prerequisites & Installation
Part C uses the same Python virtual environment and `requirements.txt` (which includes `flask`) from Part B. If you have not installed dependencies yet:
```powershell
pip install -r requirements.txt
```

### 3. How to Run Part C
```powershell
python app.py
```
Then open **`http://127.0.0.1:5000`** in your browser.

- On first startup, `app.py` reads `data/orders.csv` and `data/tickets.csv` and creates `data/support.db` with B-tree indexes.
- *(Optional)* To regenerate fresh CSV files from scratch, run `python generate_data.py` and delete `data/support.db` before running `python app.py`.

### 4. Implemented Features
- **Customer & Order Search:** Search by **phone number**, **Order ID**, or **AWB** (case-insensitive). Displays customer summary info (name, phone, pincode, open ticket count) and **all** of that customer's orders sorted newest first (`created_at DESC`).
- **Open Tickets with Editable Suggested Replies:** Lists all open tickets alongside the customer's latest order and a pre-filled status-based reply (`packed`, `shipped`, `delivered`, `returned`, or no-order fallback). Staff can edit the text and click **Send Reply & Mark Resolved** (`POST /resolve`), which saves `sent_reply` and updates the ticket status to `resolved` in `data/support.db` (and logs the sent reply to the console; external WhatsApp/email sending is not connected).
- **Important Flags:**
  - Highlights orders **shipped more than 7 days ago and still not delivered** (`DELAYED >7d`) in search results, open ticket cards, and a dedicated delayed-shipments table.
  - Highlights **customers with more than 1 open ticket** (`REPEAT`) in a top flag panel, ticket badges, and customer search summaries.

### 5. Scaling to 1 Lakh (100,000) Orders
**Yes — search in `app.py` would still be fast at 1 lakh (100,000) orders.** By contrast, scanning a 1,00,000-row CSV file line by line on every search is an $O(N)$ linear scan, which would become noticeably slow under frequent support lookups.

To keep searches fast at 1 lakh+ orders, `app.py` stores orders and tickets in **SQLite (`data/support.db`) with B-tree indexes**:
- `orders(order_id)` (`PRIMARY KEY` B-tree index)
- `orders(awb)` (`idx_orders_awb`)
- `orders(customer_phone, created_at DESC)` (`idx_orders_phone` — locates all orders for a phone number already sorted newest first without an extra sort step)
- `orders(status, created_at)` (`idx_orders_status_date` — speeds up the `>7 days shipped` flag query)
- `tickets(customer_phone, status)` (`idx_tickets_phone_status`)

With B-tree indexes, lookups by Order ID, AWB, or phone number run in $O(\log N)$ time (~17 comparisons at 1,00,000 rows), keeping searches sub-millisecond. (An in-memory hash map / Python `dict` keyed by phone, Order ID, and AWB would give $O(1)$ lookups too, while SQLite also persists ticket status updates to disk and supports sorted/filtered queries.)
