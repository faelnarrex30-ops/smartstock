"""Record Stock In / Stock Out (FR-004, FR-005, NFR-002)."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..auth import login_required
from ..services import ValidationError, inventory_service, product_service

bp = Blueprint("stock", __name__, url_prefix="/stock")


@bp.route("/record", methods=("GET", "POST"))
@login_required
def record():
    # The product and type can come pre-selected from the product list
    # (the "In" / "Out" buttons), which saves the user a step.
    selected = request.values.get("product_id", "")
    movement = request.values.get("type", "IN")
    if request.method == "POST":
        try:
            result = inventory_service.record_movement(
                selected, movement, request.form.get("quantity"),
                request.form.get("remarks"), g.user,
            )
            word = "added to" if result["type"] == "IN" else "taken from"
            message = (f'{result["quantity"]} {word} "{result["product"]}". '
                       f'New balance: {result["balance"]}.')
            if result["is_low"]:
                message += " This product is now LOW STOCK."
            flash(message, "warning" if result["is_low"] else "success")
            return redirect(url_for("stock.record", type=movement))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template(
        "stock/record.html", products=product_service.search(),
        selected=selected, movement=movement, form=request.form,
        recent=inventory_service.history(limit=5),
    )
