"""FR-007: search and filter products by name or by category."""


def cat_id(act, name):
    return act.query("SELECT category_id FROM category WHERE name=?", (name,))[0][0]


def test_TC_FR_007_1_search_by_partial_name_any_case(staff):
    page = staff.client.get("/products/?q=NOODLES").text
    assert "Instant Noodles Chicken" in page and "Cup Noodles Beef" in page
    assert "2 product(s) found." in page


def test_TC_FR_007_2_filter_by_category(staff):
    page = staff.client.get(f"/products/?category={cat_id(staff, 'Canned Goods')}").text
    for name in ["Corned Beef 150g", "Sardines 155g", "Tuna Flakes 180g"]:
        assert name in page
    assert "3 product(s) found." in page and "Coke 1.5L" not in page


def test_TC_FR_007_3_name_and_category_together(staff):
    page = staff.client.get(f"/products/?q=noodles&category={cat_id(staff, 'Instant Foods')}").text
    assert "2 product(s) found." in page


def test_TC_FR_007_4_no_match_shows_message(staff):
    page = staff.client.get("/products/?q=pizza").text
    assert "No products match your search." in page


def test_TC_FR_007_5_extra_spaces_in_search_are_ignored(staff):
    page = staff.client.get("/products/?q=%20%20coke%20").text
    assert "Coke 1.5L" in page and "1 product(s) found." in page


def test_TC_FR_007_6_special_characters_are_searched_literally(staff):
    """Found during exploratory testing (BUG-02): typing % or _ returned
    every product because they are SQL LIKE wildcards."""
    assert "No products match your search." in staff.client.get("/products/?q=%25").text
    assert "No products match your search." in staff.client.get("/products/?q=_").text
    other = staff.query("SELECT category_id FROM category WHERE name='Other'")[0][0]
    staff.post("/products/add", {"name": "Promo 50% Off Pack", "category_id": other,
                                 "quantity": "1"})
    page = staff.client.get("/products/?q=50%25").text
    assert "1 product(s) found." in page and "Promo 50% Off Pack" in page
