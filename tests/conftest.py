"""Shared test setup. Each test gets a fresh database with the sample data."""
import os
import tempfile

import pytest

from smartstock import create_app
from smartstock.db import get_db, init_db
from smartstock.seed import seed_sample_data

CSRF = "test-token"


@pytest.fixture
def app():
    folder = tempfile.mkdtemp()
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "DATABASE": os.path.join(folder, "test.sqlite"),
    })
    with app.app_context():
        init_db()
        seed_sample_data()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


class Actions:
    """Helper so tests read like the steps in the test case table."""

    def __init__(self, client, app):
        self.client = client
        self.app = app
        with client.session_transaction() as s:
            s["_csrf"] = CSRF

    def post(self, url, data=None, **kw):
        data = dict(data or {})
        data.setdefault("_csrf", CSRF)
        return self.client.post(url, data=data, **kw)

    def login(self, username, password):
        with self.client.session_transaction() as s:    # like opening the login page
            s["_csrf"] = CSRF
        r = self.post("/auth/login", {"username": username, "password": password})
        with self.client.session_transaction() as s:   # session.clear() removed it
            s["_csrf"] = CSRF
        return r

    def logout(self):
        r = self.post("/auth/logout")
        with self.client.session_transaction() as s:
            s["_csrf"] = CSRF
        return r

    def query(self, sql, params=()):
        with self.app.app_context():
            return get_db().execute(sql, params).fetchall()

    def qty(self, name):
        return self.query("SELECT quantity FROM product WHERE name = ?", (name,))[0][0]

    def product_id(self, name):
        return self.query("SELECT product_id FROM product WHERE name = ?", (name,))[0][0]

    def count_transactions(self):
        return self.query("SELECT COUNT(*) FROM stock_transaction")[0][0]

    def stock(self, name, kind, qty, remarks=""):
        return self.post("/stock/record", {
            "product_id": self.product_id(name), "type": kind,
            "quantity": qty, "remarks": remarks,
        }, follow_redirects=True)


@pytest.fixture
def act(client, app):
    return Actions(client, app)


@pytest.fixture
def owner(act):
    act.login("owner", "owner123")
    return act


@pytest.fixture
def staff(act):
    act.login("staff", "staff123")
    return act
