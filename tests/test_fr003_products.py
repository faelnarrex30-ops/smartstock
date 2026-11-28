"""FR-003: add a product with name, category and starting quantity."""


def cat_id(act, name):
    return act.query("SELECT category_id FROM category WHERE name=?", (name,))[0][0]


def test_TC_FR_003_1_staff_adds_product_and_it_appears(staff):
    r = staff.post("/products/add", {"name": "Mango Juice 250ml",
                                     "category_id": cat_id(staff, "Beverages"),
                                     "quantity": "12"}, follow_redirects=True)
    assert 'Product &#34;Mango Juice 250ml&#34; was added.' in r.text
    assert "Mango Juice 250ml" in staff.client.get("/products/").text
    assert staff.qty("Mango Juice 250ml") == 12


def test_TC_FR_003_2_starting_quantity_is_logged_in_history(staff):
    staff.post("/products/add", {"name": "Glue Stick", "quantity": "7",
                                 "category_id": cat_id(staff, "School Supplies")})
    rows = staff.query("SELECT t.type, t.quantity, t.balance_after, t.remarks"
                       " FROM stock_transaction t"
                       " JOIN product p USING (product_id) WHERE p.name='Glue Stick'")
    assert [tuple(r) for r in rows] == [("IN", 7, 7, "Starting quantity")]


def test_TC_FR_003_3_missing_name_or_category_rejected(staff):
    r1 = staff.post("/products/add", {"name": "  ", "category_id": cat_id(staff, "Snacks"),
                                      "quantity": "1"})
    r2 = staff.post("/products/add", {"name": "Crackers", "category_id": "", "quantity": "1"})
    assert "Product name is required." in r1.text
    assert "Please choose a category." in r2.text
    assert staff.query("SELECT COUNT(*) FROM product WHERE name='Crackers'")[0][0] == 0


def test_TC_FR_003_4_invalid_starting_quantity_rejected(staff):
    for bad in ["-3", "2.5", "abc", ""]:
        r = staff.post("/products/add", {"name": "Test Item", "category_id": cat_id(staff, "Other"),
                                         "quantity": bad})
        assert "whole number" in r.text, bad
    assert staff.query("SELECT COUNT(*) FROM product WHERE name='Test Item'")[0][0] == 0


def test_TC_FR_003_5_duplicate_product_name_rejected(staff):
    r = staff.post("/products/add", {"name": "coke 1.5l", "category_id": cat_id(staff, "Beverages"),
                                     "quantity": "5"})
    assert "already exists" in r.text
    assert staff.query("SELECT COUNT(*) FROM product WHERE name='Coke 1.5L'")[0][0] == 1


def test_TC_FR_003_6_only_owner_sets_reorder_level(app, staff):
    staff.post("/products/add", {"name": "Staff Item", "category_id": cat_id(staff, "Other"),
                                 "quantity": "3", "reorder_level": "99"})
    level = staff.query("SELECT reorder_level FROM product WHERE name='Staff Item'")[0][0]
    assert level == app.config["DEFAULT_REORDER_LEVEL"]          # staff value ignored
    staff.logout()
    staff.login("owner", "owner123")
    staff.post("/products/add", {"name": "Owner Item", "category_id": cat_id(staff, "Other"),
                                 "quantity": "3", "reorder_level": "12"})
    assert staff.query("SELECT reorder_level FROM product WHERE name='Owner Item'")[0][0] == 12


def test_TC_FR_003_7_edit_product_does_not_change_quantity(owner):
    pid = owner.product_id("Peanuts 100g")
    before = owner.qty("Peanuts 100g")
    owner.post(f"/products/{pid}/edit", {"name": "Peanuts 100g", "reorder_level": "7",
                                         "category_id": cat_id(owner, "Snacks"), "quantity": "999"})
    assert owner.qty("Peanuts 100g") == before
    assert owner.query("SELECT reorder_level FROM product WHERE product_id=?", (pid,))[0][0] == 7
