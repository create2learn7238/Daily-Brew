# generate_data.py
# Generates realistic sample data for Part C ("Where is my order?" support tool).
# Starts from the 4 starter orders and 2 starter tickets, then grows
# data/orders.csv to 1,000 rows and data/tickets.csv to 20 rows.
# Uses only Python's standard library.

import csv
import os
import random
from datetime import datetime, timedelta

random.seed(42)  # reproducible output

DATA_DIR = "data"
ORDERS_PATH = os.path.join(DATA_DIR, "orders.csv")
TICKETS_PATH = os.path.join(DATA_DIR, "tickets.csv")

# ── Starter rows from the assignment ─────────────────────────────────────────
STARTER_ORDERS = [
    ["DB10231", "9876500011", "Asha R",  "2026-11-20T10:12:00", "shipped",   "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", 540],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart",  "BD772110", "400050", "Beans 250g x2",       798],
    ["DB10233", "9876500011", "Asha R",  "2026-11-25T09:05:00", "packed",    "",          "",         "560034", "Instant Coffee x3",   747],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned",  "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", 540],
]

STARTER_TICKETS = [
    ["T501", "9876500011", "2026-11-26T11:00:00", "whatsapp", "where is my order??",                  "open"],
    ["T502", "9876500033", "2026-11-26T12:30:00", "email",    "I never got my coffee, refund please", "open"],
]

# ── Pools for realistic generation ───────────────────────────────────────────
FIRST_NAMES = [
    "Aarav", "Ananya", "Arjun", "Diya", "Ishaan", "Kavya", "Karan", "Neha",
    "Priya", "Rahul", "Riya", "Rohan", "Sanya", "Siddharth", "Sneha", "Vikram",
    "Aditi", "Dev", "Maya", "Nikhil", "Pooja", "Tanvi", "Varun", "Zoya",
]
LAST_INITIALS = ["A", "B", "D", "G", "J", "K", "M", "N", "P", "R", "S", "T", "V"]

PINCODES = ["560034", "400050", "110017", "500081", "600001", "411001", "380015", "700001"]

PRODUCTS = [
    ("Cold Brew 6-pack",          540),
    ("Hazelnut Cold Brew 6-pack", 570),
    ("Vanilla Cold Brew 6-pack",  570),
    ("Beans 250g",                399),
    ("Instant Coffee",            249),
    ("Curated Gift Set",          899),
]

COURIERS = [
    ("Delhivery",  "DL"),
    ("BlueDart",   "BD"),
    ("Xpressbees", "XB"),
]

STATUSES = ["delivered", "delivered", "delivered", "shipped", "shipped", "packed", "returned"]

TICKET_MESSAGES = [
    "where is my order??",
    "Tracking hasn't updated in 4 days. Please check.",
    "Order shipped last week, still not delivered.",
    "Can you share the AWB number for my order?",
    "I ordered 8 days ago, still waiting for delivery!",
    "Package shows returned, I never refused delivery.",
    "When will my packed order be dispatched?",
    "Need urgent update on my coffee order.",
]


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    # Create a pool of ~450 repeat customers so many customers have multiple orders
    customers = [
        ("9876500011", "Asha R",  "560034"),
        ("9876500022", "Rohit K", "400050"),
        ("9876500033", "Meera S", "110017"),
    ]
    for i in range(447):
        phone = f"98{76500100 + i}"
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_INITIALS)}"
        pincode = random.choice(PINCODES)
        customers.append((phone, name, pincode))

    # Build 1,000 orders total (4 starter + 996 generated)
    orders = list(STARTER_ORDERS)
    base_date = datetime(2026, 11, 10, 8, 0, 0)

    for idx in range(996):
        order_num = 10235 + idx
        order_id = f"DB{order_num}"
        phone, name, pincode = random.choice(customers)

        # Spread timestamps between 2026-11-10 and 2026-11-30
        dt = base_date + timedelta(
            days=random.randint(0, 20),
            hours=random.randint(0, 14),
            minutes=random.randint(0, 59),
        )
        created_at = dt.strftime("%Y-%m-%dT%H:%M:%S")
        status = random.choice(STATUSES)

        if status == "packed":
            courier, awb = "", ""
        else:
            courier_name, prefix = random.choice(COURIERS)
            courier = courier_name
            awb = f"{prefix}{100000 + order_num}"

        product_name, unit_price = random.choice(PRODUCTS)
        qty = random.randint(1, 3)
        items = f"{product_name} x{qty}"
        total = unit_price * qty

        orders.append([order_id, phone, name, created_at, status, courier, awb, pincode, items, total])

    with open(ORDERS_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "customer_phone", "customer_name", "created_at", "status", "courier", "awb", "pincode", "items", "total"])
        writer.writerows(orders)

    # Build 20 tickets total (2 starter + 18 generated)
    # Deliberately give a few customers >1 open ticket to test the repeat-ticket flag
    tickets = list(STARTER_TICKETS)
    extra_ticket_phones = [
        ("9876500011", "open"),      # 2nd open ticket for Asha R
        (customers[3][0], "open"),
        (customers[3][0], "open"),   # 2 open tickets for customer #3
        (customers[4][0], "open"),
        (customers[4][0], "open"),   # 2 open tickets for customer #4
        (customers[5][0], "open"),
    ]
    for i in range(6, 18):
        status = "open" if i < 14 else "resolved"
        extra_ticket_phones.append((customers[i][0], status))

    for idx, (phone, t_status) in enumerate(extra_ticket_phones):
        ticket_id = f"T{503 + idx}"
        dt = datetime(2026, 11, 25, 9, 0, 0) + timedelta(hours=idx * 5)
        channel = random.choice(["whatsapp", "email"])
        message = random.choice(TICKET_MESSAGES)
        tickets.append([ticket_id, phone, dt.strftime("%Y-%m-%dT%H:%M:%S"), channel, message, t_status])

    with open(TICKETS_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ticket_id", "customer_phone", "created_at", "channel", "message", "status"])
        writer.writerows(tickets)

    print(f"Generated {len(orders)} orders -> {ORDERS_PATH}")
    print(f"Generated {len(tickets)} tickets -> {TICKETS_PATH}")


if __name__ == "__main__":
    main()
