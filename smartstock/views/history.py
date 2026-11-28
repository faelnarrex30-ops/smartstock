"""Transaction history (FR-008). Read-only on purpose."""
from flask import Blueprint, render_template, request

from ..auth import login_required
from ..services import inventory_service, product_service

bp = Blueprint("history", __name__, url_prefix="/history")


@bp.route("/")
@login_required
def list_history():
    product_id = request.args.get("product", "")
    movement = request.args.get("type", "")
    rows = inventory_service.history(product_id, movement)
    return render_template("history.html", rows=rows, products=product_service.search(),
                           product_id=product_id, movement=movement)
