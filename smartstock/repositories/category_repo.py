"""SQL for the category table."""
from ..db import get_db


def list_categories():
    return get_db().execute(
        "SELECT c.*, COUNT(p.product_id) AS product_count"
        " FROM category c LEFT JOIN product p ON p.category_id = c.category_id"
        " GROUP BY c.category_id ORDER BY c.name"
    ).fetchall()


def find_category(category_id):
    return get_db().execute(
        "SELECT * FROM category WHERE category_id = ?", (category_id,)
    ).fetchone()


def find_category_by_name(name):
    return get_db().execute(
        "SELECT * FROM category WHERE name = ?", (name,)
    ).fetchone()


def insert_category(name):
    db = get_db()
    cur = db.execute("INSERT INTO category (name) VALUES (?)", (name,))
    db.commit()
    return cur.lastrowid
