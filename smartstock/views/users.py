"""Staff account management (FR-002, NFR-001). Owner only."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..auth import owner_required
from ..services import ValidationError, user_service

bp = Blueprint("users", __name__, url_prefix="/users")


@bp.route("/")
@owner_required
def list_users():
    return render_template("users/list.html", users=user_service.list_users())


@bp.route("/add", methods=("GET", "POST"))
@owner_required
def add():
    form = request.form
    if request.method == "POST":
        try:
            user_service.create_staff(form.get("username"), form.get("full_name"),
                                      form.get("password"))
            flash("Staff account created.", "success")
            return redirect(url_for("users.list_users"))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template("users/form.html", mode="add", account=None, form=form)


@bp.route("/<int:user_id>/edit", methods=("GET", "POST"))
@owner_required
def edit(user_id):
    account = user_service.get_user(user_id)
    if account is None:
        abort(404)
    form = request.form
    if request.method == "POST":
        try:
            user_service.update_staff(user_id, form.get("full_name"),
                                      form.get("is_active") == "1", form.get("password", ""))
            flash("Account saved.", "success")
            return redirect(url_for("users.list_users"))
        except ValidationError as err:
            flash(str(err), "error")
    return render_template("users/form.html", mode="edit", account=account, form=form)
