"""SQL for the category report and dashboard counts."""
from ..db import get_db


def stock_by_category():
    return get_db().execute(
        "SELECT c.name AS category_name,"
        " COUNT(p.product_id) AS product_count,"
        " COALESCE(SUM(p.quantity), 0) AS total_quantity,"
        " COALESCE(SUM(CASE WHEN p.quantity <= p.reorder_level THEN 1 ELSE 0 END), 0) AS low_count"
        " FROM category c LEFT JOIN product p ON p.category_id = c.category_id"
        " GROUP BY c.category_id ORDER BY c.name"
    ).fetchall()


def count_summary():
    db = get_db()
    return {
        "products": db.execute("SELECT COUNT(*) FROM product").fetchone()[0],
        "low": db.execute(
            "SELECT COUNT(*) FROM product WHERE quantity <= reorder_level"
        ).fetchone()[0],
        "categories": db.execute("SELECT COUNT(*) FROM category").fetchone()[0],
        "today_moves": db.execute(
            "SELECT COUNT(*) FROM stock_transaction"
            " WHERE date(created_at) = date('now', 'localtime')"
        ).fetchone()[0],
    }
