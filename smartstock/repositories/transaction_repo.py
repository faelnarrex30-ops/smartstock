"""SQL for reading stock_transaction (history). Rows are never updated or deleted."""
from ..db import get_db


def list_transactions(product_id=None, movement_type=None, limit=None):
    sql = (
        "SELECT t.*, p.name AS product_name, u.username, u.full_name"
        " FROM stock_transaction t"
        " JOIN product p ON p.product_id = t.product_id"
        " JOIN user u ON u.user_id = t.user_id WHERE 1 = 1"
    )
    params = []
    if product_id:
        sql += " AND t.product_id = ?"
        params.append(product_id)
    if movement_type in ("IN", "OUT"):
        sql += " AND t.type = ?"
        params.append(movement_type)
    sql += " ORDER BY t.created_at DESC, t.transaction_id DESC"
    if limit:
        sql += " LIMIT ?"
        params.append(limit)
    return get_db().execute(sql, params).fetchall()
