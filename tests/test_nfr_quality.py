"""NFR-002 (stock entry steps), NFR-003 (no data loss),
NFR-004 (add a category without changing code)."""
import re

import pytest

from smartstock import create_app
from smartstock.repositories import product_repo


def test_TC_NFR_002_1_stock_form_needs_only_three_actions(staff):
    """Count what the user must do on the Record Stock page:
    (1) choose product, (2) type quantity, (3) click Save.
    Type defaults to Stock In; remarks are optional."""
    page = staff.client.get("/stock/record").text
    form = page.split('<form class="card form stock-form"')[1].split("</form>")[0]
    required = re.findall(r"<(select|input)[^>]*\brequired\b", form)
    assert len(required) == 2                                # product + quantity
    assert len(re.findall(r'type="submit"', form)) == 1      # one Save button
    assert re.search(r'value="IN" checked', form)            # type pre-selected


def test_TC_NFR_002_2_from_product_list_only_two_actions(staff):
    pid = staff.product_id("Coke 1.5L")
    page = staff.client.get(f"/stock/record?product_id={pid}&type=OUT").text
    assert f'<option value="{pid}" selected' in page          # product already chosen
    assert re.search(r'value="OUT" checked', page)


def test_TC_NFR_003_1_saved_data_survives_app_restart(app, staff):
    staff.stock("Corned Beef 150g", "IN", "9", "Before restart")
    expected = staff.qty("Corned Beef 150g")
    # Simulate closing and reopening the program: new app object, same file.
    restarted = create_app({"TESTING": True, "SECRET_KEY": "test",
                            "DATABASE": app.config["DATABASE"]})
    with restarted.app_context():
        from smartstock.db import get_db
        db = get_db()
        qty = db.execute("SELECT quantity FROM product WHERE name='Corned Beef 150g'").fetchone()[0]
        saved = db.execute("SELECT COUNT(*) FROM stock_transaction"
                           " WHERE remarks='Before restart'").fetchone()[0]
        assert qty == expected and saved == 1


def test_TC_NFR_003_2_failure_in_middle_of_save_changes_nothing(app, staff, monkeypatch):
    """If the program fails after updating quantity but before writing the
    history row, both must be rolled back."""
    before_qty = staff.qty("Tuna Flakes 180g")
    before_moves = staff.count_transactions()

    def crash():
        raise RuntimeError("simulated crash")
    monkeypatch.setattr(product_repo, "now_text", crash)
    with app.app_context():
        with pytest.raises(RuntimeError):
            product_repo.apply_stock_movement(staff.product_id("Tuna Flakes 180g"), "IN", 5, "", 1)
    monkeypatch.undo()
    assert staff.qty("Tuna Flakes 180g") == before_qty
    assert staff.count_transactions() == before_moves


def test_TC_NFR_004_1_new_category_usable_without_code_change(owner):
    r = owner.post("/categories/", {"name": "Frozen Goods"}, follow_redirects=True)
    assert "Category added." in r.text
    cid = owner.query("SELECT category_id FROM category WHERE name='Frozen Goods'")[0][0]
    owner.post("/products/add", {"name": "Ice Candy", "category_id": cid, "quantity": "10",
                                 "reorder_level": "3"})
    owner.stock("Ice Candy", "OUT", "8")
    assert owner.qty("Ice Candy") == 2
    assert "Frozen Goods" in owner.client.get("/reports/stock").text


def test_TC_NFR_004_2_duplicate_category_rejected(owner):
    r = owner.post("/categories/", {"name": "beverages"})
    assert "already exists" in r.text
