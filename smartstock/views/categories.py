"""Category list and add (BR-002, NFR-004). Owner only."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..auth import owner_required
from ..services import ValidationError, product_service

bp = Blueprint("categories", __name__, url_prefix="/categories")


@bp.route("/", methods=("GET", "POST"))
@owner_required
def manage():
    if request.method == "POST":
        try:
            product_service.add_category(request.form.get("name"))
            flash("Category added.", "success")
            return redirect(url_for("categories.manage"))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template("categories/list.html", categories=product_service.list_categories())
