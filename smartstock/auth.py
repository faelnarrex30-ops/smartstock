"""Login, logout, access control and form protection (FR-001, NFR-001)."""
import functools
import secrets

from flask import (
    Blueprint, abort, flash, g, redirect, render_template, request, session, url_for,
)

from .services import user_service

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        user = user_service.authenticate(
            request.form.get("username"), request.form.get("password")
        )
        if user is None:
            # Same message for wrong password, unknown user or deactivated
            # account, so we do not reveal which usernames exist.
            flash("Invalid username or password, or the account is deactivated.", "error")
        else:
            session.clear()
            session["user_id"] = user["user_id"]
            return redirect(url_for("dashboard.home"))
    return render_template("login.html")


@bp.route("/logout", methods=("POST",))
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped


def owner_required(view):
    """Only the OWNER role may open these pages (NFR-001, BR-001)."""
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        if g.user["role"] != "OWNER":
            abort(403)
        return view(**kwargs)
    return wrapped


def _csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def init_app(app):
    @app.before_request
    def load_user_and_check_form():
        user_id = session.get("user_id")
        g.user = user_service.get_user(user_id) if user_id else None
        # If the owner deactivates an account, that user is logged out on
        # their next click and sent to the login page.
        # BUG-01 fix: before, we cleared the session and then the form check
        # below failed, so the user saw a confusing "form expired" error page.
        if g.user is not None and not g.user["is_active"]:
            session.clear()
            g.user = None
            flash("Your account has been deactivated. Please contact the store owner.", "error")
            return redirect(url_for("auth.login"))
        if request.method == "POST" and not app.config.get("TESTING_SKIP_CSRF"):
            sent = request.form.get("_csrf", "")
            if not sent or sent != session.get("_csrf"):
                abort(400, "The form expired. Please go back and try again.")

    app.jinja_env.globals["csrf_token"] = _csrf_token

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403,
                               message="Only the store owner can open this page."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, message="Page not found."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, message=e.description), 400
