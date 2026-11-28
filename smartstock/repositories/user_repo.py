"""SQL for the user table."""
from ..db import get_db, now_text


def find_user_by_username(username):
    return get_db().execute(
        "SELECT * FROM user WHERE username = ?", (username,)
    ).fetchone()


def find_user_by_id(user_id):
    return get_db().execute(
        "SELECT * FROM user WHERE user_id = ?", (user_id,)
    ).fetchone()


def list_users():
    return get_db().execute(
        "SELECT * FROM user ORDER BY role, full_name"
    ).fetchall()


def insert_user(username, full_name, password_hash, role):
    db = get_db()
    cur = db.execute(
        "INSERT INTO user (username, full_name, password_hash, role, is_active, created_at)"
        " VALUES (?, ?, ?, ?, 1, ?)",
        (username, full_name, password_hash, role, now_text()),
    )
    db.commit()
    return cur.lastrowid


def update_user(user_id, full_name, is_active, password_hash=None):
    db = get_db()
    if password_hash:
        db.execute(
            "UPDATE user SET full_name = ?, is_active = ?, password_hash = ? WHERE user_id = ?",
            (full_name, is_active, password_hash, user_id),
        )
    else:
        db.execute(
            "UPDATE user SET full_name = ?, is_active = ? WHERE user_id = ?",
            (full_name, is_active, user_id),
        )
    db.commit()
