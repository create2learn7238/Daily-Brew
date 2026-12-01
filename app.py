# app.py
# Daily Brew — Internal "Where Is My Order?" Support Tool (Part C)
# Built with Python, Flask, HTML/CSS, and SQLite.
#
# Run:  python app.py
# Open: http://127.0.0.1:5000

import csv
import os
import sqlite3
from datetime import datetime, timedelta
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DATA_DIR = "data"
ORDERS_CSV = os.path.join(DATA_DIR, "orders.csv")
TICKETS_CSV = os.path.join(DATA_DIR, "tickets.csv")
DB_PATH = os.path.join(DATA_DIR, "support.db")


# ── Database setup (SQLite + B-tree indexes) ──────────────────────────────────

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create SQLite tables and indexes from CSV files if support.db does not exist."""
    if os.path.exists(DB_PATH):
        return

    if not os.path.exists(ORDERS_CSV) or not os.path.exists(TICKETS_CSV):
        raise FileNotFoundError(
            "Missing data/orders.csv or data/tickets.csv. Run 'python generate_data.py' first."
        )

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE orders (
            order_id       TEXT PRIMARY KEY,
            customer_phone TEXT NOT NULL,
            customer_name  TEXT NOT NULL,
            created_at     TEXT NOT NULL,
            status         TEXT NOT NULL,
            courier        TEXT,
            awb            TEXT,
            pincode        TEXT,
            items          TEXT,
            total          INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE tickets (
            ticket_id      TEXT PRIMARY KEY,
            customer_phone TEXT NOT NULL,
            created_at     TEXT NOT NULL,
            channel        TEXT NOT NULL,
            message        TEXT NOT NULL,
            status         TEXT NOT NULL,
            sent_reply     TEXT DEFAULT ''
        )
    """)

    # B-tree indexes so lookups by phone, order_id, or AWB stay O(log N) even at 1 lakh+ rows
    cur.execute("CREATE INDEX idx_orders_phone ON orders(customer_phone, created_at DESC)")
    cur.execute("CREATE INDEX idx_orders_awb   ON orders(awb)")
    cur.execute("CREATE INDEX idx_orders_status_date ON orders(status, created_at)")
    cur.execute("CREATE INDEX idx_tickets_phone_status ON tickets(customer_phone, status)")

    with open(ORDERS_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        cur.executemany(
            """INSERT INTO orders
               (order_id, customer_phone, customer_name, created_at, status, courier, awb, pincode, items, total)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    r["order_id"], r["customer_phone"], r["customer_name"],
                    r["created_at"], r["status"], r["courier"], r["awb"],
                    r["pincode"], r["items"], int(r["total"]),
                )
                for r in rows
            ],
        )

    with open(TICKETS_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        cur.executemany(
            """INSERT INTO tickets
               (ticket_id, customer_phone, created_at, channel, message, status)
               VALUES (?, ?, ?, ?, ?, ?)""",
            [
                (
                    r["ticket_id"], r["customer_phone"], r["created_at"],
                    r["channel"], r["message"], r["status"],
                )
                for r in rows
            ],
        )

    conn.commit()
    conn.close()


# ── Business logic helpers ────────────────────────────────────────────────────

def is_delayed_shipment(order_row, now=None):
    """True if order is still 'shipped' more than 7 days after created_at."""
    if order_row["status"] != "shipped":
        return False
    now = now or datetime.now()
    created = datetime.fromisoformat(order_row["created_at"])
    return (now - created) > timedelta(days=7)


def decorate_orders(rows):
    """Convert SQLite rows to dicts and add an is_delayed flag."""
    now = datetime.now()
    result = []
    for r in rows:
        item = dict(r)
        item["is_delayed"] = is_delayed_shipment(r, now=now)
        result.append(item)
    return result


def build_suggested_reply(order_row, customer_phone):
    """Generate an editable reply based on the customer's latest order status."""
    if order_row is None:
        return (
            f"Hi! We couldn't find an order linked to {customer_phone}. "
            "Could you please share your order ID so we can check right away?"
        )

    name = order_row["customer_name"]
    oid = order_row["order_id"]
    items = order_row["items"]
    status = order_row["status"]
    courier = order_row["courier"] or "our courier partner"
    awb = order_row["awb"] or "N/A"
    date_str = order_row["created_at"][:10]

    if status == "packed":
        return (
            f"Hi {name}, your order {oid} ({items}) is currently packed and ready for dispatch. "
            "Orders ship within 1–2 business days, and we'll share your tracking link as soon as it's picked up!"
        )
    if status == "shipped":
        if is_delayed_shipment(order_row):
            return (
                f"Hi {name}, we noticed your order {oid} ({items}) shipped on {date_str} via {courier} "
                f"(AWB: {awb}) and has taken over 7 days. I'm escalating this to our logistics team right now "
                "for an urgent status check and will update you shortly."
            )
        return (
            f"Hi {name}, your order {oid} ({items}) was shipped on {date_str} via {courier} "
            f"(AWB: {awb}). Delivery usually takes 3–7 business days depending on your pin code."
        )
    if status == "delivered":
        return (
            f"Hi {name}, your order {oid} ({items}) shows as delivered via {courier} (AWB: {awb}). "
            "If you haven't received it or received a damaged item, please reply with a photo and "
            "we'll arrange a free replacement or full refund."
        )
    if status == "returned":
        return (
            f"Hi {name}, your order {oid} ({items}) was marked as returned by {courier} (AWB: {awb}). "
            "We can process a full refund or reship your order—please let us know what you'd prefer!"
        )
    return f"Hi {name}, we are checking your order {oid} and will get back to you shortly."


def search_customer_orders(conn, query):
    """Look up phone, order ID, or AWB; return (phone, orders_newest_first, matched_order_id)."""
    q = query.strip()
    if not q:
        return None, [], None

    cur = conn.cursor()
    q_upper = q.upper()

    # Exact indexed lookup on order_id (PK) or awb (idx_orders_awb)
    hit = cur.execute(
        """SELECT customer_phone, order_id FROM orders
           WHERE order_id = ? OR awb = ?
           LIMIT 1""",
        (q_upper, q_upper),
    ).fetchone()

    if hit:
        phone = hit["customer_phone"]
        matched_oid = hit["order_id"]
    else:
        phone = q
        matched_oid = None

    orders = cur.execute(
        """SELECT * FROM orders
           WHERE customer_phone = ?
           ORDER BY created_at DESC""",
        (phone,),
    ).fetchall()

    return (phone if orders else None), decorate_orders(orders), matched_oid


def get_flagged_delayed_orders(conn):
    """Return all shipped orders older than 7 days, oldest first."""
    cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
    rows = conn.execute(
        """SELECT * FROM orders
           WHERE status = 'shipped' AND created_at < ?
           ORDER BY created_at ASC""",
        (cutoff,),
    ).fetchall()
    return decorate_orders(rows)


def get_repeat_ticket_customers(conn):
    """Return customers with >1 open ticket along with their name and open count."""
    rows = conn.execute(
        """SELECT t.customer_phone,
                  COUNT(*) AS open_count,
                  (SELECT o.customer_name FROM orders o
                   WHERE o.customer_phone = t.customer_phone LIMIT 1) AS customer_name
           FROM tickets t
           WHERE t.status = 'open'
           GROUP BY t.customer_phone
           HAVING open_count > 1
           ORDER BY open_count DESC"""
    ).fetchall()
    return [dict(r) for r in rows]


def get_open_tickets_with_context(conn, repeat_counts):
    """Pair each open ticket with the customer's latest order and a suggested reply."""
    tickets = conn.execute(
        "SELECT * FROM tickets WHERE status = 'open' ORDER BY ticket_id ASC"
    ).fetchall()

    now = datetime.now()
    items = []
    for t in tickets:
        latest = conn.execute(
            """SELECT * FROM orders
               WHERE customer_phone = ?
               ORDER BY created_at DESC
               LIMIT 1""",
            (t["customer_phone"],),
        ).fetchone()

        latest_delayed = is_delayed_shipment(latest, now=now) if latest else False
        open_cnt = repeat_counts.get(t["customer_phone"], 1)

        items.append({
            "ticket": dict(t),
            "customer_name": latest["customer_name"] if latest else "Unknown Customer",
            "latest_order": dict(latest) if latest else None,
            "latest_order_delayed": latest_delayed,
            "open_ticket_count": open_cnt,
            "is_flagged": (open_cnt > 1) or latest_delayed,
            "suggested_reply": build_suggested_reply(latest, t["customer_phone"]),
        })
    return items


# ── Flask routes ──────────────────────────────────────────────────────────────

@app.route("/", methods=["GET"])
def dashboard():
    init_db()
    search_query = request.args.get("q", "").strip()
    notice = request.args.get("notice", "").strip()

    conn = get_connection()
    try:
        total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        delayed_orders = get_flagged_delayed_orders(conn)
        repeat_customers = get_repeat_ticket_customers(conn)
        repeat_counts = {r["customer_phone"]: r["open_count"] for r in repeat_customers}
        open_tickets = get_open_tickets_with_context(conn, repeat_counts)

        recent_rows = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT 10"
        ).fetchall()
        recent_orders = decorate_orders(recent_rows)

        search_orders = []
        matched_oid = None
        customer_info = None
        if search_query:
            phone, search_orders, matched_oid = search_customer_orders(conn, search_query)
            if search_orders:
                open_cnt = conn.execute(
                    "SELECT COUNT(*) FROM tickets WHERE customer_phone = ? AND status = 'open'",
                    (phone,),
                ).fetchone()[0]
                customer_info = {
                    "name": search_orders[0]["customer_name"],
                    "phone": phone,
                    "pincode": search_orders[0]["pincode"],
                    "open_tickets": open_cnt,
                }
    finally:
        conn.close()

    return render_template(
        "index.html",
        total_orders=total_orders,
        open_tickets=open_tickets,
        delayed_orders=delayed_orders,
        repeat_customers=repeat_customers,
        recent_orders=recent_orders,
        search_query=search_query,
        search_orders=search_orders,
        matched_oid=matched_oid,
        customer_info=customer_info,
        notice=notice,
    )


@app.route("/resolve", methods=["POST"])
def resolve_ticket():
    init_db()
    ticket_id = request.form.get("ticket_id", "").strip()
    reply = request.form.get("reply", "").strip()

    if ticket_id:
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE tickets SET status = 'resolved', sent_reply = ? WHERE ticket_id = ?",
                (reply, ticket_id),
            )
            conn.commit()
        finally:
            conn.close()
        print(f"[SENT REPLY] Ticket {ticket_id}: {reply}")

    return redirect(url_for("dashboard", notice=f"Reply sent and ticket {ticket_id} marked resolved."))


if __name__ == "__main__":
    init_db()
    print("Daily Brew Support Tool running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
