"""FR-002 (owner manages staff accounts) and NFR-001 (owner-only access)."""


def test_TC_FR_002_1_owner_creates_staff_who_can_login(owner):
    r = owner.post("/users/add", {"username": "maria", "full_name": "Maria Santos",
                                  "password": "maria123"}, follow_redirects=True)
    assert "Staff account created." in r.text
    owner.logout()
    owner.login("maria", "maria123")
    assert owner.client.get("/dashboard").status_code == 200


def test_TC_FR_002_2_owner_edits_staff_name_and_password(owner):
    uid = owner.query("SELECT user_id FROM user WHERE username='staff'")[0][0]
    owner.post(f"/users/{uid}/edit", {"full_name": "Store Staff Edited", "is_active": "1",
                                      "password": "newpass1"})
    name = owner.query("SELECT full_name FROM user WHERE user_id=?", (uid,))[0][0]
    assert name == "Store Staff Edited"
    owner.logout()
    assert "Invalid" in owner.login("staff", "staff123").text      # old password fails
    owner.login("staff", "newpass1")
    assert owner.client.get("/dashboard").status_code == 200


def test_TC_FR_002_3_deactivated_staff_is_logged_out_and_blocked(app, owner):
    staff_client = app.test_client()
    from conftest import Actions
    s = Actions(staff_client, app)
    s.login("staff", "staff123")
    assert staff_client.get("/dashboard").status_code == 200
    uid = owner.query("SELECT user_id FROM user WHERE username='staff'")[0][0]
    owner.post(f"/users/{uid}/edit", {"full_name": "Store Staff (sample)", "is_active": "0"})
    assert staff_client.get("/dashboard").status_code == 302       # kicked on next click
    assert "deactivated" in s.login("staff", "staff123").text


def test_TC_FR_002_7_deactivated_staff_submitting_form_goes_to_login(app, owner):
    """Staff has the Record Stock page open, owner deactivates the account,
    then staff clicks Save. Expected: nothing saved, staff sent to the login
    page with a clear message (not an error page)."""
    from conftest import Actions
    staff_client = app.test_client()
    s = Actions(staff_client, app)
    s.login("staff", "staff123")
    before = s.qty("Coke 1.5L")
    uid = owner.query("SELECT user_id FROM user WHERE username='staff'")[0][0]
    owner.post(f"/users/{uid}/edit", {"full_name": "Store Staff (sample)", "is_active": "0"})
    r = s.post("/stock/record", {"product_id": s.product_id("Coke 1.5L"), "type": "OUT",
                                 "quantity": "1"})
    assert s.qty("Coke 1.5L") == before
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]
    page = staff_client.get(r.headers["Location"]).text
    assert "account has been deactivated" in page


def test_TC_FR_002_4_duplicate_username_rejected(owner):
    r = owner.post("/users/add", {"username": "Staff", "full_name": "Copy",
                                  "password": "abcdef"})
    assert "already taken" in r.text
    assert owner.query("SELECT COUNT(*) FROM user")[0][0] == 3


def test_TC_FR_002_5_owner_account_cannot_be_deactivated(owner):
    uid = owner.query("SELECT user_id FROM user WHERE role='OWNER'")[0][0]
    r = owner.post(f"/users/{uid}/edit", {"full_name": "Owner", "is_active": "0"})
    assert "cannot be deactivated" in r.text
    assert owner.query("SELECT is_active FROM user WHERE user_id=?", (uid,))[0][0] == 1


def test_TC_FR_002_6_short_password_rejected(owner):
    r = owner.post("/users/add", {"username": "ben", "full_name": "Ben", "password": "123"})
    assert "at least 6" in r.text


def test_TC_NFR_001_1_staff_cannot_open_user_management(staff):
    assert staff.client.get("/users/").status_code == 403
    assert staff.client.get("/users/add").status_code == 403
    r = staff.post("/users/add", {"username": "hacker", "full_name": "x", "password": "abcdef"})
    assert r.status_code == 403
    assert staff.query("SELECT COUNT(*) FROM user WHERE username='hacker'")[0][0] == 0


def test_TC_NFR_001_2_staff_menu_hides_owner_pages(staff):
    page = staff.client.get("/dashboard").text
    assert "User Management" not in page and "Stock Report" not in page


def test_TC_NFR_001_3_staff_cannot_open_report_or_categories(staff):
    assert staff.client.get("/reports/stock").status_code == 403
    assert staff.client.get("/categories/").status_code == 403


def test_TC_NFR_001_4_passwords_are_not_stored_as_plain_text(owner):
    for (stored,) in owner.query("SELECT password_hash FROM user"):
        assert stored not in ("owner123", "staff123", "staff456")
        assert stored.startswith(("scrypt:", "pbkdf2:"))


def test_TC_NFR_001_5_form_without_security_token_is_refused(client):
    r = client.post("/auth/login", data={"username": "owner", "password": "owner123"})
    assert r.status_code == 400
