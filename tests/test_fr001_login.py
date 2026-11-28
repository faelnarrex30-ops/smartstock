"""FR-001: log in with username and password before using inventory functions."""
import pytest

PROTECTED = ["/dashboard", "/products/", "/products/add", "/stock/record",
             "/history/", "/reports/stock", "/users/", "/categories/"]


def test_TC_FR_001_1_valid_login_opens_dashboard(act):
    r = act.login("owner", "owner123")
    assert r.status_code == 302 and r.headers["Location"].endswith("/dashboard")
    page = act.client.get("/dashboard")
    assert page.status_code == 200 and "Go-Mart Owner (sample)" in page.text


def test_TC_FR_001_2_wrong_password_is_rejected(act):
    r = act.login("owner", "wrongpass")
    assert r.status_code == 200
    assert "Invalid username or password" in r.text
    assert act.client.get("/dashboard").status_code == 302   # still not logged in


@pytest.mark.parametrize("url", PROTECTED)
def test_TC_FR_001_3_pages_blocked_without_login(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]


def test_TC_FR_001_4_deactivated_account_cannot_login(act):
    r = act.login("staff2", "staff456")          # staff2 is deactivated in sample data
    assert "deactivated" in r.text
    assert act.client.get("/dashboard").status_code == 302


def test_TC_FR_001_5_logout_ends_session(owner):
    owner.logout()
    assert owner.client.get("/dashboard").status_code == 302


def test_TC_FR_001_6_username_is_not_case_sensitive(act):
    act.login("OWNER", "owner123")
    assert act.client.get("/dashboard").status_code == 200
