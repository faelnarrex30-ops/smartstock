"""Dashboard (home page after login)."""
from flask import Blueprint, render_template

from ..auth import login_required
from ..services import report_service

bp = Blueprint("dashboard", __name__)


@bp.route("/dashboard")
@login_required
def home():
    return render_template("dashboard.html", **report_service.dashboard_summary())
