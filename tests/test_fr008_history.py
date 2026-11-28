"""FR-008: every stock movement is saved with date, product, quantity, type and user."""
import re


def test_TC_FR_008_1_each_movement_creates_complete_history_row(staff):
    before = staff.count_transactions()
    staff.stock("Iced Tea 1L", "IN", "6", "Delivery")
    staff.stock("Iced Tea 1L", "OUT", "2", "Sold")
    assert staff.count_transactions() == before + 2
    rows = staff.query(
        "SELECT t.type, t.quantity, t.balance_after, t.created_at, u.username"
        " FROM stock_transaction t JOIN user u USING (user_id)"
        " JOIN product p USING (product_id) WHERE p.name='Iced Tea 1L'"
        " ORDER BY t.transaction_id DESC LIMIT 2")
    got = [(r[0], r[1], r[2], r[4]) for r in rows]
    assert got == [("OUT", 2, 22, "staff"), ("IN", 6, 24, "staff")]
    for r in rows:
        assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", r[3])


def test_TC_FR_008_2_rejected_movement_is_not_logged(staff):
    before = staff.count_transactions()
    staff.stock("Toothpaste 50ml", "OUT", "500")
    assert staff.count_transactions() == before


def test_TC_FR_008_3_history_page_shows_who_recorded(staff):
    staff.stock("Peanuts 100g", "OUT", "1", "Sold")
    page = staff.client.get(f"/history/?product={staff.product_id('Peanuts 100g')}").text
    assert "Peanuts 100g" in page and "staff" in page and "Sold" in page


def test_TC_FR_008_4_history_filter_by_type(staff):
    page = staff.client.get("/history/?type=OUT").text
    assert "tag-out" in page and "tag-in" not in page


def test_TC_FR_008_5_history_cannot_be_edited_or_deleted(staff):
    assert staff.post("/history/").status_code == 405
    assert staff.client.delete("/history/").status_code == 405


def test_TC_FR_008_6_balance_in_history_matches_product_quantity(owner):
    for pid, qty in owner.query("SELECT product_id, quantity FROM product"):
        last = owner.query("SELECT balance_after FROM stock_transaction WHERE product_id=?"
                           " ORDER BY created_at DESC, transaction_id DESC LIMIT 1", (pid,))
        assert last[0][0] == qty
