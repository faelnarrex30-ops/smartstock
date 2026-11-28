"""Sample data for demo and testing.

All names and numbers here are SAMPLE data made up by the team. No real
Go-Mart records are stored in the repository (Data Privacy Act / LW1 ethics).
Reorder levels are placeholders until the owner confirms the real values.
"""
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from .db import get_db

CATEGORIES = [
    "Beverages", "Snacks", "Canned Goods", "Instant Foods",
    "School Supplies", "Personal Care", "Household Items", "Other",
]

# (name, category, starting qty, reorder level)
PRODUCTS = [
    ("Coke 1.5L", "Beverages", 24, 10),
    ("Bottled Water 500ml", "Beverages", 48, 15),
    ("Iced Tea 1L", "Beverages", 18, 8),
    ("Coffee 3-in-1 Sachet", "Beverages", 60, 20),
    ("Potato Chips 60g", "Snacks", 30, 8),
    ("Chocolate Biscuits", "Snacks", 20, 6),
    ("Peanuts 100g", "Snacks", 12, 5),
    ("Corned Beef 150g", "Canned Goods", 15, 6),
    ("Sardines 155g", "Canned Goods", 36, 10),
    ("Tuna Flakes 180g", "Canned Goods", 14, 6),
    ("Instant Noodles Chicken", "Instant Foods", 72, 24),
    ("Instant Pancit Canton", "Instant Foods", 40, 24),
    ("Cup Noodles Beef", "Instant Foods", 16, 8),
    ("Ballpen Black", "School Supplies", 40, 10),
    ("Yellow Pad Paper", "School Supplies", 15, 5),
    ("Notebook 80 leaves", "School Supplies", 10, 4),
    ("Shampoo Sachet", "Personal Care", 50, 15),
    ("Bath Soap 90g", "Personal Care", 12, 5),
    ("Toothpaste 50ml", "Personal Care", 8, 4),
    ("Dishwashing Liquid 250ml", "Household Items", 10, 4),
    ("Laundry Powder 70g", "Household Items", 30, 10),
    ("Candle (pack of 4)", "Other", 6, 3),
]

# (product, type, qty, remarks, user, days ago, hour)
MOVEMENTS = [
    ("Coke 1.5L", "OUT", 6, "Sold", "staff", 3, 10),
    ("Instant Noodles Chicken", "OUT", 30, "Sold", "staff", 3, 14),
    ("Instant Pancit Canton", "OUT", 20, "Sold", "staff", 3, 16),
    ("Coke 1.5L", "OUT", 10, "Sold", "staff", 2, 11),
    ("Toothpaste 50ml", "OUT", 5, "Sold", "staff", 2, 13),
    ("Instant Noodles Chicken", "IN", 24, "Delivery", "owner", 2, 15),
    ("Bottled Water 500ml", "OUT", 20, "Sold", "staff", 2, 17),
    ("Potato Chips 60g", "OUT", 24, "Sold", "staff", 1, 9),
    ("Coffee 3-in-1 Sachet", "OUT", 25, "Sold", "staff", 1, 10),
    ("Corned Beef 150g", "OUT", 10, "Sold", "staff", 1, 12),
    ("Instant Pancit Canton", "OUT", 4, "Sold", "staff", 1, 15),
    ("Candle (pack of 4)", "OUT", 3, "Sold", "staff", 1, 18),
    ("Bottled Water 500ml", "IN", 24, "Delivery", "owner", 0, 8),
]


def seed_sample_data():
    db = get_db()
    base = datetime.now().replace(minute=0, second=0, microsecond=0)
    start = (base - timedelta(days=4)).replace(hour=8)

    def stamp(dt):
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    users = {
        "owner": ("Go-Mart Owner (sample)", "owner123", "OWNER", 1),
        "staff": ("Store Staff (sample)", "staff123", "STAFF", 1),
        "staff2": ("Former Staff (sample)", "staff456", "STAFF", 0),
    }
    user_ids = {}
    for username, (full_name, password, role, active) in users.items():
        cur = db.execute(
            "INSERT INTO user (username, full_name, password_hash, role, is_active, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (username, full_name, generate_password_hash(password), role, active, stamp(start)),
        )
        user_ids[username] = cur.lastrowid

    cat_ids = {}
    for name in CATEGORIES:
        cat_ids[name] = db.execute("INSERT INTO category (name) VALUES (?)", (name,)).lastrowid

    product_ids, qty = {}, {}
    for name, cat, start_qty, level in PRODUCTS:
        cur = db.execute(
            "INSERT INTO product (name, category_id, quantity, reorder_level, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (name, cat_ids[cat], start_qty, level, stamp(start)),
        )
        product_ids[name], qty[name] = cur.lastrowid, start_qty
        db.execute(
            "INSERT INTO stock_transaction"
            " (product_id, type, quantity, balance_after, remarks, user_id, created_at)"
            " VALUES (?, 'IN', ?, ?, 'Starting quantity', ?, ?)",
            (cur.lastrowid, start_qty, start_qty, user_ids["owner"], stamp(start)),
        )

    for name, kind, amount, remarks, who, days_ago, hour in MOVEMENTS:
        qty[name] += amount if kind == "IN" else -amount
        when = (base - timedelta(days=days_ago)).replace(hour=hour)
        db.execute(
            "INSERT INTO stock_transaction"
            " (product_id, type, quantity, balance_after, remarks, user_id, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (product_ids[name], kind, amount, qty[name], remarks, user_ids[who], stamp(when)),
        )
        db.execute("UPDATE product SET quantity = ? WHERE product_id = ?",
                   (qty[name], product_ids[name]))
    db.commit()
