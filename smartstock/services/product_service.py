"""Product and category rules (FR-003, FR-006, FR-007, NFR-004, BR-002, BR-003).

LW9 audit F2: this module no longer imports Flask. The default reorder
level is passed in by the view, so the rules can be tested without a web app.
"""
from ..repositories import category_repo, product_repo
from . import ValidationError
from .validators import clean_text, whole_number


def add_product(name, category_id, starting_qty, reorder_level, user, default_level):
    name = clean_text(name, "Product name")
    category = _get_category(category_id)
    qty = whole_number(starting_qty, "Starting quantity", minimum=0)
    # Only the owner decides reorder levels (SRS 2.3). Staff-added products
    # get the default level until the owner changes it.
    if user["role"] == "OWNER" and str(reorder_level or "").strip() != "":
        level = whole_number(reorder_level, "Reorder level", minimum=0)
    else:
        level = default_level
    if product_repo.find_product_by_name(name):
        raise ValidationError(f'A product named "{name}" already exists.')
    return product_repo.insert_product_with_opening_stock(
        name, category["category_id"], qty, level, user["user_id"]
    )


def edit_product(product_id, name, category_id, reorder_level, user):
    product = product_repo.find_product(product_id)
    if product is None:
        raise ValidationError("Product not found.")
    name = clean_text(name, "Product name")
    category = _get_category(category_id)
    if user["role"] == "OWNER":
        level = whole_number(reorder_level, "Reorder level", minimum=0)
    else:
        level = product["reorder_level"]
    same_name = product_repo.find_product_by_name(name)
    if same_name and same_name["product_id"] != product["product_id"]:
        raise ValidationError(f'A product named "{name}" already exists.')
    product_repo.update_product_details(product["product_id"], name,
                                        category["category_id"], level)


def get_product(product_id):
    return product_repo.find_product(product_id)


def search(name_text="", category_id="", low_only=False):
    """FR-007: search by name (partial, not case sensitive) and/or filter
    by category. Blank values mean 'no filter'."""
    name_text = " ".join((name_text or "").split())
    cat = int(category_id) if str(category_id or "").isdigit() else None
    return product_repo.search_products(name_text, cat, bool(low_only))


def low_stock_products():
    """FR-006: products at or below their own reorder level."""
    return product_repo.search_products(low_only=True)


def list_categories():
    return category_repo.list_categories()


def add_category(name):
    """NFR-004: categories are data, so adding one needs no code change."""
    name = clean_text(name, "Category name", 40)
    if category_repo.find_category_by_name(name):
        raise ValidationError(f'Category "{name}" already exists.')
    return category_repo.insert_category(name)


def _get_category(category_id):
    if not str(category_id or "").isdigit():
        raise ValidationError("Please choose a category.")
    category = category_repo.find_category(int(category_id))
    if category is None:
        raise ValidationError("Please choose a valid category.")
    return category
