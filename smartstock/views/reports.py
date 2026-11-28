"""Basic stock report grouped by category (FR-009). Owner only."""
from flask import Blueprint, render_template

from ..auth import owner_required
from ..services import report_service

bp = Blueprint("reports", __name__, url_prefix="/reports")


@bp.route("/stock")
@owner_required
def stock_report():
    return render_template("reports.html", **report_service.category_report())
