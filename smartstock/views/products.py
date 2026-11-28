"""Product list, search/filter, add and edit (FR-003, FR-006, FR-007)."""
from flask import (
    Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for,
)

from ..auth import login_required
from ..services import ValidationError, product_service

bp = Blueprint("products", __name__, url_prefix="/products")


@bp.route("/")
@login_required
def list_products():
    q = request.args.get("q", "")
    category_id = request.args.get("category", "")
    low_only = request.args.get("low") == "1"
    items = product_service.search(q, category_id, low_only)
    return render_template(
        "products/list.html", products=items, categories=product_service.list_categories(),
        q=q, category_id=category_id, low_only=low_only,
    )


@bp.route("/add", methods=("GET", "POST"))
@login_required
def add():
    form = request.form
    if request.method == "POST":
        try:
            product_service.add_product(
                form.get("name"), form.get("category_id"), form.get("quantity"),
                form.get("reorder_level"), g.user, current_app.config["DEFAULT_REORDER_LEVEL"],
            )
            flash(f'Product "{" ".join(form.get("name", "").split())}" was added.', "success")
            return redirect(url_for("products.list_products"))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template("products/form.html", mode="add", product=None,
                           form=form, categories=product_service.list_categories())


@bp.route("/<int:product_id>/edit", methods=("GET", "POST"))
@login_required
def edit(product_id):
    product = product_service.get_product(product_id)
    if product is None:
        abort(404)
    form = request.form
    if request.method == "POST":
        try:
            product_service.edit_product(
                product_id, form.get("name"), form.get("category_id"),
                form.get("reorder_level"), g.user,
            )
            flash("Product details were saved.", "success")
            return redirect(url_for("products.list_products"))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template("products/form.html", mode="edit", product=product,
                           form=form, categories=product_service.list_categories())
