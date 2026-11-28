"""Database connection helpers (data access layer).

Only this module and the repositories package talk to SQLite directly.
"""
import sqlite3
from datetime import datetime

import click
from flask import current_app, g


def get_db():
    """Return one SQLite connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def now_text():
    """Current local date and time, saved as text (YYYY-MM-DD HH:MM:SS)."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db():
    """Create all tables. This deletes existing data."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """flask --app smartstock init-db"""
    init_db()
    click.echo("Database created (empty).")


@click.command("seed-db")
def seed_db_command():
    """flask --app smartstock seed-db  (creates tables + sample data)"""
    from .seed import seed_sample_data

    init_db()
    seed_sample_data()
    click.echo("Database created with sample data.")
    click.echo("Sample accounts -> owner / owner123   staff / staff123")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
