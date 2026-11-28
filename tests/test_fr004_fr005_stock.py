"""FR-004 (stock in) and FR-005 (stock out) with automatic quantity update."""


def test_TC_FR_004_1_stock_in_increases_by_exact_amount(staff):
    before = staff.qty("Sardines 155g")
    r = staff.stock("Sardines 155g", "IN", "12", "Delivery")
    assert staff.qty("Sardines 155g") == before + 12
    assert f"New balance: {before + 12}" in r.text


def test_TC_FR_004_2_invalid_quantity_rejected_and_stock_unchanged(staff):
    before = staff.qty("Sardines 155g")
    moves = staff.count_transactions()
    for bad in ["0", "-5", "2.5", "abc", ""]:
        r = staff.stock("Sardines 155g", "IN", bad)
        assert "whole number greater than 0" in r.text or "at least 1" in r.text, bad
    assert staff.qty("Sardines 155g") == before
    assert staff.count_transactions() == moves


def test_TC_FR_004_3_owner_can_also_record_stock_in(owner):
    before = owner.qty("Ballpen Black")
    owner.stock("Ballpen Black", "IN", "5")
    assert owner.qty("Ballpen Black") == before + 5


def test_TC_FR_005_1_stock_out_decreases_by_exact_amount(staff):
    before = staff.qty("Instant Noodles Chicken")
    staff.stock("Instant Noodles Chicken", "OUT", "6", "Sold")
    assert staff.qty("Instant Noodles Chicken") == before - 6


def test_TC_FR_005_2_stock_out_more_than_available_is_rejected(staff):
    before = staff.qty("Toothpaste 50ml")          # 3 in sample data
    moves = staff.count_transactions()
    r = staff.stock("Toothpaste 50ml", "OUT", str(before + 1))
    assert "Not enough stock" in r.text
    assert staff.qty("Toothpaste 50ml") == before
    assert staff.count_transactions() == moves


def test_TC_FR_005_3_stock_out_of_all_remaining_goes_to_zero(staff):
    before = staff.qty("Toothpaste 50ml")
    staff.stock("Toothpaste 50ml", "OUT", str(before))
    assert staff.qty("Toothpaste 50ml") == 0


def test_TC_FR_005_4_unknown_product_or_type_rejected(staff):
    r1 = staff.post("/stock/record", {"product_id": "9999", "type": "OUT", "quantity": "1"})
    r2 = staff.post("/stock/record", {"product_id": staff.product_id("Coke 1.5L"),
                                      "type": "SWAP", "quantity": "1"})
    assert "Product not found." in r1.text
    assert "Please choose Stock In or Stock Out." in r2.text
