"""Stock-in / stock-out rules (FR-004, FR-005, FR-008, BR-004).

Decision DEC-01 (recorded in the change log): an outgoing quantity that is
bigger than the current stock is rejected, so quantity can never go below 0.
"""
from ..repositories import product_repo, transaction_repo
from . import ValidationError
from .validators import whole_number

MOVEMENT_TYPES = ("IN", "OUT")


def record_movement(product_id, movement_type, quantity, remarks, user):
    if movement_type not in MOVEMENT_TYPES:
        raise ValidationError("Please choose Stock In or Stock Out.")
    if not str(product_id or "").isdigit():
        raise ValidationError("Please choose a product.")
    product = product_repo.find_product(int(product_id))
    if product is None:
        raise ValidationError("Product not found.")
    qty = whole_number(quantity, "Quantity", minimum=1)
    remarks = " ".join((remarks or "").split())[:120]

    if movement_type == "OUT" and qty > product["quantity"]:
        raise ValidationError(
            f'Not enough stock. "{product["name"]}" only has {product["quantity"]} left.'
        )
    try:
        new_balance = product_repo.apply_stock_movement(
            product["product_id"], movement_type, qty, remarks, user["user_id"]
        )
    except ValueError:
        # Someone else took the stock first (two windows open).
        raise ValidationError("Not enough stock. Please refresh and try again.")

    return {
        "product": product["name"],
        "type": movement_type,
        "quantity": qty,
        "balance": new_balance,
        "is_low": new_balance <= product["reorder_level"],
    }


def history(product_id="", movement_type="", limit=None):
    pid = int(product_id) if str(product_id or "").isdigit() else None
    return transaction_repo.list_transactions(pid, movement_type or None, limit)
