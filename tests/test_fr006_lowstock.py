"""FR-006: flag a product as low stock when quantity reaches or falls below its reorder level."""


def low_names(act):
    return {r[0] for r in act.query("SELECT name FROM product WHERE quantity <= reorder_level")}


def test_TC_FR_006_1_falling_below_level_shows_flag(staff):
    # Sardines: 36 on hand, reorder level 10
    staff.stock("Sardines 155g", "OUT", "27")              # -> 9
    r = staff.client.get("/products/?q=Sardines")
    assert "LOW STOCK" in r.text
    dashboard = staff.client.get("/dashboard").text
    restock_box = dashboard.split("Needs restocking")[1].split("Recent stock")[0]
    assert "Sardines 155g" in restock_box


def test_TC_FR_006_2_exactly_at_level_counts_as_low(staff):
    staff.stock("Sardines 155g", "OUT", "26")              # -> 10, level is 10
    assert "Sardines 155g" in low_names(staff)
    assert "LOW STOCK" in staff.client.get("/products/?q=Sardines").text


def test_TC_FR_006_3_saving_warns_when_product_becomes_low(staff):
    r = staff.stock("Sardines 155g", "OUT", "30")
    assert "now LOW STOCK" in r.text


def test_TC_FR_006_4_restocking_clears_flag(staff):
    staff.stock("Sardines 155g", "OUT", "30")               # -> 6 (low)
    staff.stock("Sardines 155g", "IN", "24")                # -> 30
    assert "Sardines 155g" not in low_names(staff)
    assert "LOW STOCK" not in staff.client.get("/products/?q=Sardines").text


def test_TC_FR_006_5_each_product_uses_its_own_level(owner):
    # Same quantity, different levels -> only one is low (owner's point in E1)
    pid = owner.product_id("Yellow Pad Paper")             # 15 on hand
    cat = owner.query("SELECT category_id FROM product WHERE product_id=?", (pid,))[0][0]
    owner.post(f"/products/{pid}/edit", {"name": "Yellow Pad Paper", "category_id": cat,
                                         "reorder_level": "15"})
    assert "Yellow Pad Paper" in low_names(owner)
    assert "Ballpen Black" not in low_names(owner)


def test_TC_FR_006_6_low_stock_filter_lists_only_low_items(staff):
    page = staff.client.get("/products/?low=1").text
    expected = low_names(staff)
    assert f"{len(expected)} product(s) found." in page
    for name in expected:
        assert name in page
