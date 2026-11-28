"""Basic category stock report (FR-009)."""
from ..repositories import product_repo, report_repo, transaction_repo
from ..db import now_text


def category_report():
    rows = report_repo.stock_by_category()
    return {
        "rows": rows,
        "total_products": sum(r["product_count"] for r in rows),
        "total_quantity": sum(r["total_quantity"] for r in rows),
        "total_low": sum(r["low_count"] for r in rows),
        "generated_at": now_text(),
        "details": product_repo.search_products(),
    }


def dashboard_summary():
    return {
        "counts": report_repo.count_summary(),
        "low_items": product_repo.search_products(low_only=True),
        "recent": transaction_repo.list_transactions(limit=8),
    }
