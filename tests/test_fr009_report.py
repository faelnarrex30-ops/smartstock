"""FR-009: basic report of current stock levels grouped by category."""
import re


def test_TC_FR_009_1_report_totals_match_product_records(owner):
    page = owner.client.get("/reports/stock").text
    expected = owner.query(
        "SELECT c.name, COUNT(p.product_id), COALESCE(SUM(p.quantity), 0)"
        " FROM category c LEFT JOIN product p USING (category_id) GROUP BY c.category_id")
    for name, count, total in expected:
        cell = r'<td class="r">(\d+)</td>'
        row = re.search(rf"<td>{re.escape(name)}</td>{cell}{cell}", page)
        assert row, name
        assert (int(row.group(1)), int(row.group(2))) == (count, total)


def test_TC_FR_009_2_report_updates_after_stock_movement(owner):
    owner.stock("Coke 1.5L", "IN", "10")
    total = owner.query("SELECT SUM(quantity) FROM product p JOIN category c USING (category_id)"
                        " WHERE c.name='Beverages'")[0][0]
    assert re.search(rf"<td>Beverages</td><td class=\"r\">\d+</td><td class=\"r\">{total}</td>",
                     owner.client.get("/reports/stock").text)


def test_TC_FR_009_3_grand_total_row(owner):
    page = owner.client.get("/reports/stock").text
    grand = owner.query("SELECT SUM(quantity) FROM product")[0][0]
    assert re.search(rf"<th>Total</th><th class=\"r\">\d+</th><th class=\"r\">{grand}</th>", page)
