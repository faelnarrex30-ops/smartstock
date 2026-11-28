"""SQL for the product table, including the stock movement that
changes quantity and writes history in one database transaction."""
from ..db import get_db, now_text


PRODUCT_SELECT = (
    "SELECT p.*, c.name AS category_name,"
    " CASE WHEN p.quantity <= p.reorder_level THEN 1 ELSE 0 END AS is_low"
    " FROM product p JOIN category c ON c.category_id = p.category_id"
)


def search_products(name_text="", category_id=None, low_only=False):
    sql = PRODUCT_SELECT + " WHERE 1 = 1"
    params = []
    if name_text:
        # BUG-02 fix: escape % and _ so they are searched as normal
        # characters, not as SQL wildcards.
        safe = name_text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " AND p.name LIKE ? ESCAPE '\\'"
        params.append(f"%{safe}%")
    if category_id:
        sql += " AND p.category_id = ?"
        params.append(category_id)
    if low_only:
        sql += " AND p.quantity <= p.reorder_level"
    sql += " ORDER BY p.name"
    return get_db().execute(sql, params).fetchall()


def find_product(product_id):
    return get_db().execute(
        PRODUCT_SELECT + " WHERE p.product_id = ?", (product_id,)
    ).fetchone()


def find_product_by_name(name):
    return get_db().execute(
        "SELECT * FROM product WHERE name = ?", (name,)
    ).fetchone()


def insert_product_with_opening_stock(name, category_id, quantity, reorder_level, user_id):
    """Insert a product. If it has a starting quantity, also log it as an
    IN transaction so the history matches the quantity (BR-004)."""
    db = get_db()
    stamp = now_text()
    try:
        cur = db.execute(
            "INSERT INTO product (name, category_id, quantity, reorder_level, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (name, category_id, quantity, reorder_level, stamp),
        )
        product_id = cur.lastrowid
        if quantity > 0:
            db.execute(
                "INSERT INTO stock_transaction"
                " (product_id, type, quantity, balance_after, remarks, user_id, created_at)"
                " VALUES (?, 'IN', ?, ?, 'Starting quantity', ?, ?)",
                (product_id, quantity, quantity, user_id, stamp),
            )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return product_id


def update_product_details(product_id, name, category_id, reorder_level):
    """Quantity is not editable here on purpose; it only changes through
    stock transactions."""
    db = get_db()
    db.execute(
        "UPDATE product SET name = ?, category_id = ?, reorder_level = ? WHERE product_id = ?",
        (name, category_id, reorder_level, product_id),
    )
    db.commit()


def apply_stock_movement(product_id, movement_type, quantity, remarks, user_id):
    """Change the quantity and write the history row in ONE database
    transaction, so both are saved or neither is (NFR-003)."""
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT quantity FROM product WHERE product_id = ?", (product_id,)
        ).fetchone()
        if row is None:
            raise LookupError("Product not found.")
        if movement_type == "IN":
            new_balance = row["quantity"] + quantity
        else:
            new_balance = row["quantity"] - quantity
        if new_balance < 0:
            raise ValueError("not enough stock")
        db.execute(
            "UPDATE product SET quantity = ? WHERE product_id = ?",
            (new_balance, product_id),
        )
        db.execute(
            "INSERT INTO stock_transaction"
            " (product_id, type, quantity, balance_after, remarks, user_id, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (product_id, movement_type, quantity, new_balance, remarks or None,
             user_id, now_text()),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return new_balance
